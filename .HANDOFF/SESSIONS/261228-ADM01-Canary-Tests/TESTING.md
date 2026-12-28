# ADM01 self-canary test evidence

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Focused client regression, real self-canary stop and evidence limits.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Final run summary

Focused offline PyST: **18 discovered, 13 passed, zero failed, five deliberately skipped, exit 0**. The five live cases also executed successfully within the single complete-flow offline test using mocked transport and synthetic observer exports. No live pass is inferred from that fixture.

Actual self-canary: **preflight ERROR/BLOCKED**, one anonymous GET, HTTP 200, expected build header absent. Zero test methods ran and no payload was sent. The five device cases remain unaccepted.

## Relations

| Relation | Document |
|---|---|
| Findings and next action | [README.md](README.md) |
| Invocation, exact limits and observation format | [Tests README](../../../tests/README.md) |
| Original candidate Windows totals | [97-pass/one-fail/five-skip record](../261228-ADM01-Windows-Regression/TESTING.md) |

## Offline validation

From the isolated repository root, using the existing Python 3.14.11 and registered ipscan PyST 0.1.4 runtime:

```text
<Python executable> <registered ipscan/pyst.py> --no-spinner -v post deploy
```

`SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS` and `PYST_MODE` were unset; bytecode generation was disabled. The wrapper restored process environment/location. It selected exactly `test_post_deploy.py` and `test_post_deploy_client.py`. No new dependencies were installed.

The 13 offline tests cover false 404/500/login successes; absent/wrong/duplicate build headers; explicit POST-405 versus GET; HTML/wrong-JSON/429 rejection false positives; marked request payloads and no network retry; six-request/response-size limits; redirect refusal; invalid configuration; all three backend aliases and exact marker matching; matching LOW/VIP/SIEM evidence; stopping after evidence failure; complete five-case sequence; and preflight failure before any payload.

Pylance syntax checks passed for both Python files. Pylance diagnostics contained no errors or warnings; only unused callback-parameter hints were reported. No full post-edit candidate regression was run: these focused checks cover the changed tests, and the original exact-candidate full-run evidence remains unchanged. The Windows snapshot permission failure is not fixed or weakened.

## Actual self-canary baseline

At `2026-12-28T08:38:10.961371Z`, ran only:

```text
python -B -m unittest -f -v tests.python.test_post_deploy.TrustedSourcePostDeployTests.test_10_clean_trusted_request_is_not_blocked
```

The process used the previously established self-canary HTTPS origin, `/`, the current candidate marker and known anonymous page title. TLS verification remained enabled; no credentials, environment proxy or protected-app route were used.

| Observation | Result |
|---|---|
| Method / count | One anonymous GET; no follow-up |
| HTTP | 200 |
| Build header | Absent; expected `v0.4.1-rc.261224.1` |
| Response SHA-256 | `6e0bdaf8ed3d20d1b78dd38b6a1a5cb5c14693a0ea312d293966294ed11ec399` |
| Test result | `setUpClass` error; zero test methods; exit 1 |
| Disposition | Stop before XFF/payloads; reconcile actual deployed source |

Known-body assertion follows build validation and was not reached. A response digest and HTTP 200 are not source identity or body-content acceptance. The initial TLS connection succeeded with verification enabled; broader TLS-policy validation is not claimed.

Read only the existing local collector JSON afterward. It identifies the previously established canary attachment; its rule definition has no marker code, while the per-VIP marker record is `1`. Cached configuration can lag and is not authoritative live source/readback. No collector task, device API, credential helper or directory lookup was invoked.

## Restricted receipts and boundaries

The Copilot session workspace retains `Test-SwagWafCanaryClient-261228.ps1`, `swagwaf-261228-canary-client.log`, `swagwaf-261228-canary-client-result.json`, `Invoke-SwagWafSelfCanaryBaseline-261228.ps1`, `swagwaf-261228-self-canary-baseline.log`, `swagwaf-261228-self-canary-baseline-result.json` and `swagwaf-261228-self-canary-cache.json`. These contain exact local command/path/target details and are not staged or published.

Existing Markdown-header checks passed for all eight new/updated review/test Markdown documents. New-session and tests-README relative file targets exist. The repository's limited public-document redactor and whitespace checks passed for the changed documents and Python files; this is not a comprehensive secret scan. Candidate source/examples remain unchanged. The validation procedure and receipt are retained as `Validate-SwagWafCanaryDocs-261228.py` and `swagwaf-261228-canary-docs-validation.json`; the global board was updated separately in place.

No medium/high/LOW payload, rate burst, deployment, DG change, HA sync, runtime reset, protected-app login, LDAP/AD operation or IIS logging/authentication change occurred. No temporary device fixtures or privileges were created. Existing local and unrelated checkout changes were preserved.
