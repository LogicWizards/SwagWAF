#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   test_update_dg.py
# --------------------------------------------------------------------------
# ABSTRACT: Verify complete, fail-closed parsing before destructive DG updates.
# CREATED:  260731 BY: Sol(GPT5.6)::Copilot:MAC-00
# UPDATED:  260731 BY: Sol(GPT5.6)::Copilot:MAC-00
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# --------------------------------------------------------------------------

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
UPDATER_PATH = REPO_ROOT / "examples" / "data-groups" / "update-dg.py"
PATTERNS_PATH = (
    REPO_ROOT / "examples" / "data-groups" / "dg_swagwaf_jailbreak_patterns.conf"
)
TRUSTED_PATH = (
    REPO_ROOT / "examples" / "data-groups" / "dg_swagwaf_trusted_sources.conf"
)
SOURCE_EXCEPTION_PATH = (
    REPO_ROOT / "examples" / "data-groups" / "example-vip_sources_DG.conf"
)

spec = importlib.util.spec_from_file_location("update_dg", UPDATER_PATH)
update_dg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update_dg)


class DataGroupParserTests(unittest.TestCase):
    def test_shipped_pattern_data_group_has_68_records(self):
        self.assertEqual(len(update_dg.parse_conf(PATTERNS_PATH)), 68)

    def test_escaped_role_keys_are_preserved(self):
        names = {record["name"] for record in update_dg.parse_conf(PATTERNS_PATH)}
        self.assertTrue(
            {'"role":"assistant"', '"role":"developer"', '"role":"system"'}
            <= names
        )

    def test_trusted_source_metadata_is_preserved(self):
        self.assertEqual(
            update_dg.parse_conf(TRUSTED_PATH),
            [
                {
                    "name": "192.0.2.0/24",
                    "data": (
                        "owner=EXAMPLE;service=SYNTHETIC;ticket=CHG0123456;"
                        "expires=2026-12-31"
                    ),
                }
            ],
        )

    def test_source_exception_timestamp_and_metadata_are_preserved(self):
        self.assertEqual(
            update_dg.parse_dg_meta(SOURCE_EXCEPTION_PATH),
            ("Common", "example-vip_sources_DG", "ip"),
        )
        self.assertEqual(
            update_dg.parse_conf(SOURCE_EXCEPTION_PATH),
            [
                {
                    "name": "192.0.2.0/24",
                    "data": (
                        "mode=rate-observe;owner=SYNTHETIC;reason=shared-egress;"
                        "expires=2027-01-15T12:00:00Z"
                    ),
                }
            ],
        )

    def test_malformed_record_rejects_partial_replacement(self):
        content = """ltm data-group internal /Common/broken {
    records {
        "good" {
            data HIGH
        }
        "bad" {
            unsupported HIGH
        }
    }
    type string
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.conf"
            path.write_text(content)
            with self.assertRaisesRegex(ValueError, "refusing destructive replacement"):
                update_dg.parse_conf(path)

    def test_inline_malformed_record_rejects_partial_replacement(self):
        content = """ltm data-group internal /Common/broken {
    records {
        "good" { data HIGH }
        "bad" { unsupported HIGH }
    }
    type string
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken-inline.conf"
            path.write_text(content)
            with self.assertRaisesRegex(ValueError, "refusing destructive replacement"):
                update_dg.parse_conf(path)


IP_CONF = """ltm data-group internal /Common/dg_t {
    records {
        "192.0.2.5" { data "owner=A" }
        "198.51.100.0/24" { data "owner=B" }
    }
    type ip
}
"""
LIVE_SAME = [
    {"name": "192.0.2.5/32", "data": "owner=A"},
    {"name": "198.51.100.0/24", "data": "owner=B"},
]
LIVE_OLD = [{"name": "203.0.113.9/32", "data": "owner=OLD"}]
DG_PATH = "/mgmt/tm/ltm/data-group/internal/~Common~dg_t"
PASSWORD = "SENTINEL-NOT-A-REAL-PASSWORD"


class FakeBigIP:
    """In-memory stand-in for the REST calls; records every request."""

    def __init__(self, live=None, live_type="ip", mutation_status=200,
                 mutation_error=None, applies=True, sync="In Sync"):
        self.live, self.live_type = live, live_type
        self.mutation_status, self.mutation_error = mutation_status, mutation_error
        self.applies, self.sync = applies, sync
        self.calls = []

    def __call__(self, bigip, auth, method, path, body=None, ctx=None, timeout=30):
        self.calls.append((method, path))
        if method == "GET" and path == DG_PATH:
            if self.live is None:
                return 404, {}
            return 200, {"type": self.live_type, "records": self.live}
        if method == "GET" and path == update_dg.SYNC_STATUS_PATH:
            status = {"description": self.sync}
            return 200, {"entries": {"u": {"nestedStats": {"entries": {"status": status}}}}}
        if method in ("PUT", "POST"):
            if self.mutation_error:
                raise self.mutation_error
            if 200 <= self.mutation_status < 300 and self.applies:
                self.live = body["records"]
            return self.mutation_status, {}
        raise AssertionError(f"unexpected request {method} {path}")

    @property
    def methods(self):
        return [method for method, _ in self.calls]


class SafeApplyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.conf = self.root / "dg_t.conf"
        self.conf.write_text(IP_CONF)
        self.snapshots = self.root / "snaps"

    def run_main(self, fake, *extra, conf=None):
        argv = ["bigip.example.test", "admin", str(conf or self.conf),
                "--snapshot-dir", str(self.snapshots), *extra]
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(update_dg, "rest", fake), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = update_dg.main(argv, prompt=lambda _: PASSWORD)
        self.assertNotIn(PASSWORD, out.getvalue() + err.getvalue())
        return code, out.getvalue(), err.getvalue()

    def assert_windows_private_acl(self, path):
        script = """
$path = $env:SWAGWAF_TEST_ACL_PATH
$acl = if ([IO.Directory]::Exists($path)) {
    [IO.Directory]::GetAccessControl($path)
} else {
    [IO.File]::GetAccessControl($path)
}
$sd = [Security.AccessControl.RawSecurityDescriptor]::new($acl.Sddl)
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$allowed = @($user, 'S-1-5-18', 'S-1-5-32-544')
if (-not ($sd.ControlFlags -band [Security.AccessControl.ControlFlags]::DiscretionaryAclProtected)) {
    throw 'DACL is not protected'
}
if ($sd.Owner.Value -notin $allowed -or $null -eq $sd.DiscretionaryAcl) {
    throw 'Owner or DACL is invalid'
}
foreach ($ace in $sd.DiscretionaryAcl) {
    if ($ace.AceType -ne [Security.AccessControl.AceType]::AccessAllowed -or
        $ace.SecurityIdentifier.Value -notin $allowed) {
        throw 'DACL contains an unexpected ACE'
    }
}
"""
        env = os.environ.copy()
        env["SWAGWAF_TEST_ACL_PATH"] = str(path)
        result = subprocess.run(
            [os.path.join(os.environ["SystemRoot"], "System32", "WindowsPowerShell",
                          "v1.0", "powershell.exe"),
             "-NoProfile", "-NonInteractive", "-Command", script],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_preview_is_read_only_by_default(self):
        fake = FakeBigIP(live=LIVE_OLD)
        code, out, _ = self.run_main(fake)
        self.assertEqual(code, 0)
        self.assertEqual(fake.methods, ["GET"])
        self.assertIn("PREVIEW ONLY", out)
        self.assertFalse(self.snapshots.exists())

    def test_matching_destination_is_a_noop_even_with_apply(self):
        fake = FakeBigIP(live=LIVE_SAME)
        code, out, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, 0)
        self.assertEqual(fake.methods, ["GET"])
        self.assertIn("NO-OP", out)
        self.assertFalse(self.snapshots.exists())

    def test_apply_snapshots_then_mutates_once_then_reads_back(self):
        fake = FakeBigIP(live=LIVE_OLD)
        code, out, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, 0, out)
        self.assertEqual(fake.methods, ["GET", "PUT", "GET", "GET"])
        (snapshot,) = self.snapshots.glob("*.json")
        if os.name == "nt":
            self.assert_windows_private_acl(self.snapshots)
            self.assert_windows_private_acl(snapshot)
        else:
            self.assertEqual(snapshot.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(snapshot.read_text())["records"], LIVE_OLD)
        self.assertIn("READBACK OK", out)
        self.assertIn("SYNC OK", out)

    def test_missing_destination_creates_with_a_single_post(self):
        fake = FakeBigIP(live=None)
        code, out, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, 0, out)
        self.assertEqual(fake.methods, ["GET", "POST", "GET", "GET"])
        self.assertFalse(self.snapshots.exists())

    def test_ambiguous_mutation_is_not_retried_or_redirected(self):
        fake = FakeBigIP(live=LIVE_OLD, mutation_error=update_dg.AmbiguousOutcome("timed out"))
        code, _, err = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_AMBIGUOUS)
        self.assertEqual(fake.methods, ["GET", "PUT"])
        self.assertIn("AMBIGUOUS", err)
        self.assertEqual(len(list(self.snapshots.glob("*.json"))), 1)

    def test_server_error_is_ambiguous_and_never_retried(self):
        fake = FakeBigIP(live=LIVE_OLD, mutation_status=503)
        code, _, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_AMBIGUOUS)
        self.assertEqual(fake.methods, ["GET", "PUT"])

    def test_vanished_destination_is_not_recreated_by_fallback(self):
        fake = FakeBigIP(live=LIVE_OLD, mutation_status=404)
        code, _, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertNotIn("POST", fake.methods)

    def test_readback_mismatch_is_reported(self):
        fake = FakeBigIP(live=LIVE_OLD, applies=False)
        code, _, err = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_READBACK)
        self.assertEqual(fake.methods, ["GET", "PUT", "GET"])

    def test_unverified_ha_sync_is_reported(self):
        fake = FakeBigIP(live=LIVE_OLD, sync="Changes Pending")
        code, _, err = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_SYNC)
        self.assertIn("SYNC NOT VERIFIED", err)

    def test_invalid_conf_fails_before_prompt_or_network(self):
        bad = self.root / "bad.conf"
        bad.write_text(IP_CONF.replace('"192.0.2.5"', '"not-an-ip"'))
        fake = FakeBigIP(live=LIVE_OLD)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(update_dg, "rest", fake), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = update_dg.main(
                ["bigip.example.test", "admin", str(bad), "--apply"],
                prompt=lambda _: self.fail("prompted despite invalid input"),
            )
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertEqual(fake.calls, [])

    def test_destination_type_mismatch_blocks_the_change(self):
        fake = FakeBigIP(live=LIVE_OLD, live_type="string")
        code, _, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertEqual(fake.methods, ["GET"])

    def test_snapshot_failure_blocks_the_change(self):
        self.snapshots.write_text("a file where the snapshot directory should be")
        fake = FakeBigIP(live=LIVE_OLD)
        code, _, _ = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertEqual(fake.methods, ["GET"])

    def test_snapshot_only_failure_is_reported(self):
        fake = FakeBigIP(live=LIVE_OLD)
        with mock.patch.object(update_dg, "write_snapshot", side_effect=PermissionError("ACL refused")):
            code, _, err = self.run_main(fake, "--snapshot-only")
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertEqual(fake.methods, ["GET"])
        self.assertIn("snapshot failed", err)

    @unittest.skipUnless(os.name == "nt", "Windows ACL policy")
    def test_private_snapshot_directory_can_be_reused(self):
        self.assertEqual(self.run_main(FakeBigIP(live=LIVE_OLD), "--snapshot-only")[0], 0)
        self.assertEqual(self.run_main(FakeBigIP(live=LIVE_OLD), "--snapshot-only")[0], 0)
        snapshots = list(self.snapshots.glob("*.json"))
        self.assertEqual(len(snapshots), 2)
        for snapshot in snapshots:
            self.assert_windows_private_acl(snapshot)

    @unittest.skipUnless(os.name == "nt", "Windows ACL policy")
    def test_existing_broad_snapshot_directory_blocks_the_change(self):
        self.snapshots.mkdir()
        script = """
$acl = [Security.AccessControl.DirectorySecurity]::new()
$acl.SetAccessRuleProtection($true, $false)
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User
$acl.SetOwner($user)
foreach ($sid in @($user.Value, 'S-1-1-0')) {
    $rule = [Security.AccessControl.FileSystemAccessRule]::new(
        [Security.Principal.SecurityIdentifier]::new($sid), 'FullControl',
        'ContainerInherit, ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
}
[IO.Directory]::SetAccessControl($env:SWAGWAF_TEST_ACL_PATH, $acl)
"""
        env = os.environ.copy()
        env["SWAGWAF_TEST_ACL_PATH"] = str(self.snapshots)
        subprocess.run(
            [os.path.join(os.environ["SystemRoot"], "System32", "WindowsPowerShell",
                          "v1.0", "powershell.exe"),
             "-NoProfile", "-NonInteractive", "-Command", script],
            env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        fake = FakeBigIP(live=LIVE_OLD)
        code, _, err = self.run_main(fake, "--apply")
        self.assertEqual(code, update_dg.EXIT_INVALID)
        self.assertEqual(fake.methods, ["GET"])
        self.assertIn("snapshot", err.lower())
        self.assertEqual(list(self.snapshots.iterdir()), [])

    def test_shipped_data_groups_pass_validation(self):
        for path, dg_type in ((PATTERNS_PATH, "string"), (TRUSTED_PATH, "ip"),
                              (SOURCE_EXCEPTION_PATH, "ip")):
            update_dg.validate_records(update_dg.parse_conf(path), dg_type)


if __name__ == "__main__":
    unittest.main()
