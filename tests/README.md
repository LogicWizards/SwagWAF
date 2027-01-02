# SwagWAF tests and bounded self-canary

```
# --------------------------------------------------------------------------
# NOTES:    tests/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline regression and five bounded anonymous IIS self-canary cases.
# CREATED:  260731 BY: Sol(GPT5.6)::Copilot:MAC-00
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards
# UPDATED:  261231 BY: Joe Negron - LogicWizards - rc.261231.1 default build
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261231.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current test implementation | [test_post_deploy.py](python/test_post_deploy.py) |
| Offline checks of the canary client | [test_post_deploy_client.py](python/test_post_deploy_client.py) |
| Current source identity and scope | [MAC09 bootstrap](../.HANDOFF/SESSIONS/261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |
| Full candidate Windows regression | [261228 Windows QA](../.HANDOFF/SESSIONS/261228-ADM01-Windows-Regression/TESTING.md) |
| Self-canary implementation and attempted baseline | [261228 canary tests](../.HANDOFF/SESSIONS/261228-ADM01-Canary-Tests/README.md) |
| Live operator workflow and recovery | [Device cases and AS-BUILT](../docs/testing-v04-device.md) |

## Offline first

Use the existing registered [PyST](https://github.com/wwwizards/pyst) runtime; the verified runtime here is ipscan's `pyst.py` v0.1.4, not an installed standalone CLI. From the repository root, with `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS` and `PYST_MODE` unset:

```text
python <registered ipscan/pyst.py> --no-spinner -v post deploy
```

This selects both post-deploy files: the five live cases skip, while the offline client tests run with mocked transport and synthetic backend/SIEM observations. The latter include the entire five-case flow, explicit IIS POST-405 handling and refusal to continue after a bad preflight. They are not BIG-IP or SIEM acceptance.

Omit `post deploy` to run the full suite. The iRule isolation cases additionally require `tclsh` on PATH. The data-group cases use a mocked transport; the subsequent [Windows snapshot fix and regression](../.HANDOFF/SESSIONS/261230-ADM01-Windows-Snapshot-Fix/TESTING.md) retain the POSIX mode assertion and test Windows ACLs separately. Do not install dependencies just to run these standard-library tests.

## One complete self-canary checklist

Use the existing anonymous root backed by our own IIS host, not protected-app login or an assumed `/v1/chat/completions` API. The VIP is on a production cluster.

1. Confirm the exact approved isolated VIP, tester/source, window, change reference, observers and rollback owner. This test client changes no appliance, IIS, authentication, directory, group, attachment or HA configuration.
2. Before traffic, reconcile deployed source and attachment order against the tested commit/hash in the current bootstrap. Confirm one enforcing rule, per-VIP `canary_build_header=1`, effective settings, source exceptions and approved synthetic patterns. A marker is an identity aid, not source readback or authentication. Do not retry an ambiguous deployment.
3. Keep the saved original source, attachments, per-VIP records/absence, HA/control baseline and exact operator restore procedure available. Do not modify shared defaults or trigger config-sync from these tests.
4. Configure the explicit live opt-ins and known normal backend content below. TLS verifies by default; the client connects directly without an environment proxy. Never use a relaxed-TLS run as certificate-trust evidence.
5. Run the clean case alone first. It sends exactly one anonymous GET. HTTP 200, exactly one expected build marker and known normal body text are all required. Redirects, login/error pages, 404/500, unexpected blocks, missing markers or transport failures stop further traffic.
6. Prepare bounded backend and SIEM exports with the observation fields below. The operator/collector must make the new request's observation available within the configured spacing; the tests do not fetch logs or change logging. Confirm LOW/MEDIUM fixtures before enabling the tiered-DG switch. Missing inputs skip the affected case as BLOCKED, never PASS.
7. Run the five-case class with fail-fast. At most six requests are issued: baseline GET, XFF GET, clean POST, LOW POST, MEDIUM POST, HIGH POST. HIGH runs last; it may create violation/block state. No rate burst, retry loop, redirect follow-up, reset or cross-VIP test is included. Each request has a ten-second timeout and a 64-KiB response limit. Any observed assertion, transport or evidence failure stops the remaining requests even when discovery does not use fail-fast.
8. Retain private stdout/stderr receipts, UTC times, exact source/build mapping and observer exports. Record blocked cases and residual state. The operator restores only approved changes and verifies cleanup/control health; configuration rollback does not clear runtime counters. No broad table clear, automatic sync or temporary privilege change is performed here.

## Configuration and invocation

Set these only in the authorized test process; use the actual approved URL and a known stable substring from the normal anonymous page. Values below are examples, not discovered infrastructure:

```bash
export SWAGWAF_VIP="https://canary.example.test"
export SWAGWAF_RUN_SECURITY_TESTS=1
export SWAGWAF_TEST_PATH="/"
export SWAGWAF_EXPECT_BUILD="<exact reviewed and deployed build marker>"
export SWAGWAF_EXPECT_BODY="known normal anonymous page text"
python -m unittest -f -v tests.python.test_post_deploy.TrustedSourcePostDeployTests.test_10_clean_trusted_request_is_not_blocked
```

The URL must be an HTTPS origin without credentials, path, query or fragment. `SWAGWAF_TEST_PATH` defaults to `/`; it must remain on that origin and cannot contain a query. An old API deployment can explicitly select its approved path, but must also satisfy the normal GET/build/content contract; it is not assumed to be compatible.

Normal POSTs default to HTTP 200 and the same known body text as GET. A static IIS root can legitimately reject the method. If its normal behavior is verified and approved, explicitly set `SWAGWAF_EXPECT_POST_STATUS=405` and `SWAGWAF_EXPECT_POST_BODY` to known IIS method-not-allowed content. This does not make arbitrary errors acceptable: both the clean and LOW POST must carry the single correct build marker and expected content, and their full response bodies must match. GET must still return 200.

`SWAGWAF_TEST_WAIT_SECONDS` defaults to zero and accepts 0–30 seconds after each response, including time for an approved log collector. For a private/self-signed canary, `SWAGWAF_VERIFY_TLS=0` explicitly relaxes verification for that process only; record the deviation. Do not add a blanket trust bypass or credentials.

After preflight and observation readiness:

```text
python -m unittest -f -v tests.python.test_post_deploy.TrustedSourcePostDeployTests
```

Each request prints a JSON receipt containing UTC, method, status, build-header values, body SHA-256 and a unique marker: `A2M8-SWAGWAF--TEST-<case>-<random-run-id>`. POSTs put that marker in the JSON prompt as well as URI and user agent. No local username is added automatically; the existing `SWAGWAF_TEST_USER` option can supply an explicit non-secret ticket/operator tag of at most 32 characters before the random suffix, with unsupported characters replaced by hyphens. Save the output in the approved restricted evidence location, not public Git.

## What each case proves

| Case | Required observations |
|---|---|
| Clean | Anonymous GET 200, exactly one expected build header and known normal backend content. This is not a trusted-source membership test. |
| Client-XFF | Same normal response after supplying synthetic `203.0.113.99`; backend W3C evidence must show all three aliases equal the independently expected selected client. |
| LOW | Approved tiered DG with `restricted=LOW`; clean POST baseline and LOW response must match, plus an actual `LOW_RISK` event in the supplied SIEM export for this marker and VIP. |
| MEDIUM | Approved tiered DG with `hypothetically=MEDIUM`; HTTP 400 JSON `error=invalid_request`, without a backend build marker. |
| HIGH | With the approved tiered DG: HTTP 403 JSON `error=forbidden`. Without it, the static fallback rejects a first hit with HTTP 400 JSON `error=invalid_request` and returns 403 only once the violation threshold blocks. Neither may carry a backend build marker; an HTML authentication denial, 429 or unrelated JSON error cannot pass. |

### Backend evidence

Set `SWAGWAF_BACKEND_LOG` to an approved UTF-8 W3C export and `SWAGWAF_EXPECT_CLIENT_IP` to the independently established selected client address. The export must include `cs-uri-query`, `cs(X-Forwarded-For)`, `cs(X-Forward-For)` and `cs(X-Custom-XFF)` in its `#Fields:` header. Those values must be captured from the actual backend request, not reconstructed from the tester's supplied header.

The XFF test requires exactly one row with the current exact `synthetic_test` marker; all three decoded aliases must equal the expected selected client. Missing/custom fields, duplicate matches or preserved spoofed values fail rather than proving sanitization. These tests do not configure IIS custom logging.

### SIEM evidence and tiered patterns

Set `SWAGWAF_SIEM_LOG` to an approved UTF-8 text export of received SIEM events and `SWAGWAF_EXPECT_VIP` to the exact partition-qualified canary name. The LOW check requires a `SWAGWAF|LOW_RISK|...` record whose `vip` and URI query marker match this request exactly. A local device log is not substituted for SIEM receipt; unrelated events/markers cannot pass. Supply bounded exports of at most 1 MiB.

Set `SWAGWAF_EXPECT_PATTERN_DG=1` only after confirming the approved tiered data group and its LOW/MEDIUM fixtures are loaded for this source. With no tiered group, LOW logging and MEDIUM are BLOCKED; the static HIGH fallback can still be tested. The client never creates groups or claims that missing fixtures passed.
