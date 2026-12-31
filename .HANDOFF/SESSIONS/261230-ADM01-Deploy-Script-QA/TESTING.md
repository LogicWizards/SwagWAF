# Deployment script QA results

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline deployment-suite results and explicit acceptance limits.
# CREATED: 261230 BY: Joe Negron - LogicWizards
# UPDATED: 261230 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| QA handoff | [README.md](README.md) |
| Delivery agent bootstrap | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Product suite runner | [Test-SwagWafStandalone.ps1](../../../deploy/Test-SwagWafStandalone.ps1) |
| Product cases | [Standalone.Tests.ps1](../../../deploy/tests/Standalone.Tests.ps1) |

## Final run summary

**2026-12-30T19:12–19:20Z, `ADM01.QA`: pre-commit gate PASS on the `dev` working tree.** PyST (ipscan `pyst.py` v0.1.4, from the repo root, live variables unset): 121 tests, 116 passed, 0 failed, 5 live cases skipped. SwagWAF PSST (`deploy\Test-SwagWafStandalone.ps1`): 8/8 passed. `git diff --check` was clean, and `check-headers.py` passed on all changed files. Running bare `unittest discover` from `tests\python` fails to import `test_post_deploy_client`, which is expected: the suite is designed to run from the repository root, as [tests/README.md](../../../tests/README.md) documents.

**2026-12-30T12:28–12:30Z, `ADM01.QA`: canary DEPLOYED and live-tested on `0.4.1-rc.261230.1`.** After the owner's HA sync, the pre-checks showed `ACTIVE`, `In Sync`, and an attachment unchanged from the before-state. The REST cutover created `iRule-SwagWAF_rc261230_1`, and its readback matched SHA-256 `a1f4c38cfe252cc3d8ee1c4dbad4f77373af155868223513ab54e58ffc2affc1`. It then swapped only the canary VIP's attachment, and readback showed only the new rule. The smoke GET passed. After the change, the cluster was `ACTIVE` with `Changes Pending`. At the owner's direction, it was config-synced at 12:35Z and confirmed `In Sync`, with only the new rule attached. No save command was issued. The credential was the vault password over certificate-validated TLS, with no keys.

| Live case | Result |
|---|---|
| Clean GET | **PASS**: 200, one `v0.4.1-rc.261230.1` build header, expected body |
| HIGH POST (static fallback) | **PASS**: 400 JSON `invalid_request` from the F5, no backend marker |
| Client-XFF | SKIPPED: needs `SWAGWAF_BACKEND_LOG` (backend W3C export) |
| LOW / MEDIUM | SKIPPED: tiered pattern DG not deployed on the canary |

The first live run failed HIGH because `test_90` hard-coded 403. [testing-v17.1.md](../../../docs/testing-v17.1.md) and earlier live sessions document 400 for a first static-fallback hit and 403 for the DG or threshold block. The test now selects the expected response from `SWAGWAF_EXPECT_PATTERN_DG`. A new offline case covers the no-DG path, and the offline client suite passed 14/14. The Tcl suite (80/80) covers the iRule.

Rollback: reattach the original rule from the protected before-state, then delete the staged rule. The cutover script performs that sequence automatically on failure.

**Earlier, same day: 80 passed, 0 failed on draft `0.4.1-rc.261230.1`.** The new Tcl regression reproduced the old `RULE_INIT` overwriting other rules' statics, then passed with the revision-prefixed names. Repeat with `python -B -m unittest test_irule_vip_isolation` from `tests\python` with `tclsh` on PATH.

Certificate-validated HTTPS readback confirmed another VIP's rule uses `static::debug`, which the old candidate would set on save. Effective cross-VIP policy was `WARN_ONLY`. The cutover was held until the owner's HA sync completed.

**Earlier repin, `ADM01.QA`: toolkit PSST 42/42 and SwagWAF PSST 8/8, offline against the old candidate.** The product package reads A2M8-F5 commit `a762472`. The runs covered synthetic rule-only cutover on manual-sync HA, compile command generation, preflight rejection of substituted source, and scoped rollback without a data-group write. Those passes do not certify the draft or HTTPS mutation.

## Earlier run

**2026-12-30 06:11:43–06:12:04 UTC, `ADM01.QA`: PASS offline; BLOCKED for live deployment.** The product branch was `qa/261230-canary-source-reconciliation` at `6f40351f143d30fd21b7c4831d937f36d09b4785`. Both suites used the existing PSST 0.6.2 runners with network context and automatic installation disabled.

| Suite | Command, from its repository root | Result |
|---|---|---|
| Shared F5 core and SSH adapter | `pwsh -File pwsh\Test-F5Standalone.ps1 -ResultPath <private-result.json>` | 33 passed, 0 failed, 0 skipped |
| SwagWAF bundle and plan | `pwsh -File deploy\Test-SwagWafStandalone.ps1 -F5Repository <local-a2m8-f5-repo> -ResultPath <private-result.json>` | 7 passed, 0 failed, 0 skipped |

The product suite builds a pinned bundle, plans using the exact committed candidate and synthetic state, checks record and attachment behavior, rejects unsafe input and tampering, and verifies that unapproved live actions and both Apply/Restore remain blocked. The shared suite tests synthetic object, SSH adapter and consolidation behavior. The tested shared-library files match the pinned F5 commit `eacd9d6851f85e85946e91d28c428a0a63d8db5f`; product packaging reads that committed blob.

The three new session files and two updated project records passed the existing Markdown header and public-document redactor checks. New-session relative links and whitespace passed; the candidate, deployment scripts and test files were unchanged. The configured redactor rules are not a complete disclosure scan.

## Limits of the earlier offline run

The earlier offline run did not use credentials or contact the device. Its Windows snapshot failure was fixed and retested in the [Windows snapshot fix and regression](../261230-ADM01-Windows-Snapshot-Fix/TESTING.md). Neither that earlier regression nor this focused Tcl rerun establishes end-to-end live acceptance.
