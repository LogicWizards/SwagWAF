#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_post_deploy_client.py
# --------------------------------------------------------------------------
# ABSTRACT: Prove the self-canary checks reject false positives without traffic.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261231 BY: Joe Negron - LogicWizards - default build rc.261231.1
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261231.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------

import contextlib
import io
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.parse
from email.message import Message
from pathlib import Path
from unittest import mock

from tests.python import test_post_deploy as canary


BUILD = "v0.4.1-rc.261231.1"
NORMAL = b"Known anonymous IIS page"
POST_NORMAL = b"Known IIS method-not-allowed page"
CLIENT = "192.0.2.10"


def headers(builds=(BUILD,), content_type="text/html"):
    result = Message()
    result["Content-Type"] = content_type
    for build in builds:
        result["X-SwagWAF-Build"] = build
    return result


class Response(io.BytesIO):
    def __init__(self, status=200, body=NORMAL, response_headers=None):
        super().__init__(body)
        self.code = status
        self.headers = response_headers if response_headers is not None else headers()


class CanaryClientTests(unittest.TestCase):
    def client(self):
        client = canary.CanaryClient("https://canary.example.test", "/", BUILD, NORMAL.decode())
        client.opener = mock.Mock()
        return client

    def test_bad_backend_status_or_content_cannot_pass_baseline(self):
        for status, body in ((404, NORMAL), (500, NORMAL), (401, NORMAL), (200, b"Login page")):
            with self.subTest(status=status, body=body):
                client = self.client()
                observed = canary.Observation(status, headers(), body, "marker")
                with self.assertRaises(AssertionError):
                    client.normal(observed)
                self.assertTrue(client.stopped)
                with self.assertRaises(AssertionError):
                    client.request("must-not-send")
                client.opener.open.assert_not_called()

    def test_wrong_missing_or_duplicate_build_stops_canary(self):
        for builds in ((), ("old-build",), (BUILD, BUILD)):
            with self.subTest(builds=builds):
                client = self.client()
                with self.assertRaises(AssertionError):
                    client.normal(canary.Observation(200, headers(builds), NORMAL, "marker"))
                self.assertTrue(client.stopped)

    def test_405_is_only_normal_for_explicit_post_contract(self):
        client = self.client()
        observed = canary.Observation(405, headers(), POST_NORMAL, "marker")
        with self.assertRaises(AssertionError):
            client.normal(observed, post=True)
        client = canary.CanaryClient(
            "https://canary.example.test", "/", BUILD, NORMAL.decode(),
            post_status=405, post_body=POST_NORMAL.decode(),
        )
        client.normal(observed, post=True)
        with self.assertRaises(AssertionError):
            client.normal(observed)

    def test_auth_html_wrong_error_or_429_is_not_a_payload_pass(self):
        cases = [
            (403, b"Forbidden", headers((), "text/html")),
            (403, b'{"error":"other"}', headers((), "application/json")),
            (403, b"not-json", headers((), "application/json")),
            (403, b"[]", headers((), "application/json")),
            (429, b'{"error":"forbidden"}', headers((), "application/json")),
            (403, b'{"error":"forbidden"}', headers((BUILD,), "application/json")),
        ]
        for status, body, response_headers in cases:
            with self.subTest(status=status, body=body, builds=response_headers.get_all("X-SwagWAF-Build")):
                client = self.client()
                with self.assertRaises(AssertionError):
                    client.rejected(canary.Observation(status, response_headers, body, "marker"), 403, "forbidden")
                self.assertTrue(client.stopped)

    def test_request_is_marked_bounded_and_never_retried(self):
        client = self.client()
        client.opener.open.side_effect = urllib.error.URLError("synthetic transport failure")
        with self.assertRaises(urllib.error.URLError):
            client.request("high-risk", "synthetic prompt")
        self.assertEqual(client.opener.open.call_count, 1)
        request = client.opener.open.call_args.args[0]
        marker = urllib.parse.parse_qs(urllib.parse.urlsplit(request.full_url).query)["synthetic_test"][0]
        self.assertIn(marker, json.loads(request.data)["prompt"])
        self.assertIn(marker, request.get_header("User-agent"))
        self.assertTrue(client.stopped)
        with self.assertRaises(AssertionError):
            client.request("again")
        self.assertEqual(client.opener.open.call_count, 1)

    def test_request_budget_and_oversized_response_stop_before_more_traffic(self):
        client = self.client()
        client.opener.open.side_effect = lambda *args, **kwargs: Response()
        with contextlib.redirect_stdout(io.StringIO()):
            for index in range(6):
                client.request(str(index))
        with self.assertRaises(AssertionError):
            client.request("seventh")
        self.assertEqual(client.opener.open.call_count, 6)
        client = self.client()
        client.opener.open.return_value = Response(body=b"x" * (canary.MAX_BODY + 1))
        with self.assertRaisesRegex(AssertionError, "64 KiB"):
            client.request("oversized")
        self.assertTrue(client.stopped)

    def test_redirect_handler_refuses_followup(self):
        handler = canary.NoRedirects()
        with self.assertRaisesRegex(AssertionError, "no follow-up"):
            handler.redirect_request(None, None, 302, "", Message(), "https://other.example.test/")

    def test_unsafe_target_or_missing_normal_body_fails_before_network(self):
        cases = [
            ("http://canary.example.test", "/", "known", 200),
            ("https://user:password@canary.example.test", "/", "known", 200),
            ("https://canary.example.test/protected", "/", "known", 200),
            ("https://canary.example.test", "//other.example.test/", "known", 200),
            ("https://canary.example.test", "/?query=1", "known", 200),
            ("https://canary.example.test", "/", "", 200),
            ("https://canary.example.test", "/", " \n", 200),
            ("https://canary.example.test", "/", "known", 500),
        ]
        with mock.patch.object(canary.urllib.request, "build_opener") as opener:
            for base, path, body, status in cases:
                with self.subTest(base=base, path=path, status=status):
                    with self.assertRaises(ValueError):
                        canary.CanaryClient(base, path, BUILD, body, post_status=status)
            opener.assert_not_called()
        with self.assertRaises(ValueError):
            canary.CanaryClient(
                "https://canary.example.test", "/", BUILD, NORMAL.decode(), post_body="",
            )

    def test_backend_requires_all_three_aliases_and_exact_request(self):
        marker = "A2M8-SWAGWAF--TEST-xff-unique"
        field_line = "#Fields: cs-uri-query cs(X-Forwarded-For) cs(X-Forward-For) cs(X-Custom-XFF)"
        row = "synthetic_test={} {} {} {}".format(marker, CLIENT, CLIENT, CLIENT)
        canary.verify_backend_aliases([field_line, row], marker, CLIENT)
        for bad_rows in (
            [row.replace(marker, marker + "-old")],
            [row.replace(CLIENT, "203.0.113.99", 1)],
            [row, row],
            ["synthetic_test=" + marker],
        ):
            with self.subTest(rows=bad_rows):
                with self.assertRaises(AssertionError):
                    canary.verify_backend_aliases([field_line] + bad_rows, marker, CLIENT)

    def test_low_event_requires_correct_siem_event_vip_and_marker(self):
        marker = "A2M8-SWAGWAF--TEST-low-unique"
        line = "prefix SWAGWAF|LOW_RISK|vip=/Common/canary|uri=/?synthetic_test=" + marker
        canary.verify_low_event([line], marker, "/Common/canary")
        for bad in (
            line.replace("LOW_RISK", "INJECTION_ATTEMPT"),
            line.replace("/Common/canary", "/Common/other"),
            line + "-old",
        ):
            with self.subTest(line=bad):
                with self.assertRaises(AssertionError):
                    canary.verify_low_event([bad], marker, "/Common/canary")

    def test_bad_evidence_stops_remaining_requests(self):
        case = canary.TrustedSourcePostDeployTests()
        case.client = self.client()
        with self.assertRaises(AssertionError):
            case.verify_evidence(canary.verify_low_event, [], "new-marker", "/Common/canary")
        self.assertTrue(case.client.stopped)
        with self.assertRaises(AssertionError):
            case.client.request("high-risk", "must-not-send")
        case.client.opener.open.assert_not_called()

    def test_full_five_case_canary_flow_against_synthetic_observations(self):
        with tempfile.TemporaryDirectory() as directory:
            backend = Path(directory) / "backend.log"
            siem = Path(directory) / "siem.log"
            backend.write_text("", encoding="utf-8")
            siem.write_text("", encoding="utf-8")
            environment = {
                "SWAGWAF_EXPECT_BODY": NORMAL.decode(),
                "SWAGWAF_EXPECT_BUILD": BUILD,
                "SWAGWAF_EXPECT_POST_STATUS": "405",
                "SWAGWAF_EXPECT_POST_BODY": POST_NORMAL.decode(),
                "SWAGWAF_TEST_WAIT_SECONDS": "0",
                "SWAGWAF_EXPECT_PATTERN_DG": "1",
                "SWAGWAF_BACKEND_LOG": str(backend),
                "SWAGWAF_EXPECT_CLIENT_IP": CLIENT,
                "SWAGWAF_SIEM_LOG": str(siem),
                "SWAGWAF_EXPECT_VIP": "/Common/canary",
            }
            opener = mock.Mock()

            def serve(request, timeout):
                marker = urllib.parse.parse_qs(urllib.parse.urlsplit(request.full_url).query)["synthetic_test"][0]
                if "xff" in marker:
                    backend.write_text(
                        "#Fields: cs-uri-query cs(X-Forwarded-For) cs(X-Forward-For) cs(X-Custom-XFF)\n"
                        "synthetic_test={} {} {} {}\n".format(marker, CLIENT, CLIENT, CLIENT),
                        encoding="utf-8",
                    )
                if "low-risk" in marker:
                    siem.write_text(
                        "SWAGWAF|LOW_RISK|vip=/Common/canary|uri=/?synthetic_test=" + marker,
                        encoding="utf-8",
                    )
                if "medium-risk" in marker:
                    raise urllib.error.HTTPError(
                        request.full_url, 400, "", headers((), "application/json"),
                        io.BytesIO(b'{"error":"invalid_request"}'),
                    )
                if "high-risk" in marker:
                    return Response(403, b'{"error":"forbidden"}', headers((), "application/json"))
                if request.get_method() == "POST":
                    raise urllib.error.HTTPError(
                        request.full_url, 405, "", headers(), io.BytesIO(POST_NORMAL),
                    )
                return Response()

            opener.open.side_effect = serve
            result = unittest.TestResult()
            with mock.patch.dict(os.environ, environment, clear=True), \
                    mock.patch.object(canary, "VIP", "https://canary.example.test"), \
                    mock.patch.object(canary.TrustedSourcePostDeployTests, "__unittest_skip__", False), \
                    mock.patch.object(canary.urllib.request, "build_opener", return_value=opener), \
                    contextlib.redirect_stdout(io.StringIO()):
                suite = unittest.defaultTestLoader.loadTestsFromTestCase(canary.TrustedSourcePostDeployTests)
                suite.run(result)
            self.assertEqual(result.testsRun, 5)
            self.assertEqual(result.errors, [])
            self.assertEqual(result.failures, [])
            self.assertEqual(result.skipped, [])
            self.assertEqual(
                [call.args[0].get_method() for call in opener.open.call_args_list],
                ["GET", "GET", "POST", "POST", "POST", "POST"],
            )

    def test_high_risk_without_pattern_dg_expects_static_fallback_rejection(self):
        for status, body, passes in ((400, b'{"error":"invalid_request"}', True), (403, b'{"error":"forbidden"}', False)):
            opener = mock.Mock()

            def serve(request, timeout, status=status, body=body):
                if request.get_method() == "POST":
                    raise urllib.error.HTTPError(
                        request.full_url, status, "", headers((), "application/json"), io.BytesIO(body),
                    )
                return Response()

            opener.open.side_effect = serve
            result = unittest.TestResult()
            with mock.patch.dict(os.environ, {"SWAGWAF_EXPECT_BODY": NORMAL.decode(), "SWAGWAF_EXPECT_BUILD": BUILD}, clear=True), \
                    mock.patch.object(canary, "VIP", "https://canary.example.test"), \
                    mock.patch.object(canary.TrustedSourcePostDeployTests, "__unittest_skip__", False), \
                    mock.patch.object(canary.urllib.request, "build_opener", return_value=opener), \
                    contextlib.redirect_stdout(io.StringIO()):
                unittest.TestSuite([canary.TrustedSourcePostDeployTests("test_90_high_risk_payload_is_rejected")]).run(result)
            with self.subTest(status=status):
                self.assertEqual(result.wasSuccessful(), passes)

    def test_wrong_preflight_build_sends_no_payloads(self):
        opener = mock.Mock()
        opener.open.return_value = Response(response_headers=headers(("old-build",)))
        result = unittest.TestResult()
        with mock.patch.dict(os.environ, {"SWAGWAF_EXPECT_BODY": NORMAL.decode()}, clear=True), \
                mock.patch.object(canary, "VIP", "https://canary.example.test"), \
                mock.patch.object(canary.TrustedSourcePostDeployTests, "__unittest_skip__", False), \
                mock.patch.object(canary.urllib.request, "build_opener", return_value=opener), \
                contextlib.redirect_stdout(io.StringIO()):
            unittest.defaultTestLoader.loadTestsFromTestCase(canary.TrustedSourcePostDeployTests).run(result)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(opener.open.call_count, 1)
        self.assertEqual(opener.open.call_args.args[0].get_method(), "GET")


if __name__ == "__main__":
    unittest.main(verbosity=2)
