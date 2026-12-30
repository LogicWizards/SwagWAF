# ADM01 Windows test record

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Exact-candidate Windows offline regression and ACL evidence limits.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# STATUS:   FAIL; 97 PASS; 1 FAIL; 5 SKIPPED; EXIT 1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Final run summary

2026-12-28 08:20:58.533 to 08:21:17.598 UTC: **103 discovered, 97 passed, one failed, five skipped, exit 1**. Test duration: 18.281 seconds. All 79 iRule stub cases passed; data-group tests had 18 passes and the one snapshot failure. The candidate worktree was clean before and after the suite; only new review documentation was added later.

| Relation | Document |
|---|---|
| Criterion return and remaining scope | [README.md](README.md) |
| All IDs, outcomes and sanitized metadata | [offline-results.json](offline-results.json) |
| Bootstrap followed | [261227 AutoExec](../261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |

## Identity and runtime

| Item | Observed |
|---|---|
| Tested `dev` commit | `a57b50b61f6688ea22a5c69f296c641a0f3b7228` |
| MAC09 tested base | `486d1840a05b8181dfcf0731081c177bc23be937` |
| Difference from tested base | Only the three 261227 session documents, `.HANDOFF/STATE.md`, and `TRESTLE-BOARD.md` |
| Committed source SHA-256 | `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f` |
| Raw Windows checkout SHA-256 | `58bb5c23258628e2e782566e2f037b3d65544d9e3f68a17ab3b8934b6efdc37f` |
| Checkout normalization | Replacing CRLF with LF gives byte-for-byte equality with committed source; no other normalization |
| Revision / marker | `0.4.1-rc.261224.1` / `X-SwagWAF-Build: v0.4.1-rc.261224.1` |
| Default preference | Source contains `cross_vip_action WARN_ONLY`; this is not live settings readback |
| OS | Windows Server 2022, build 20348 |
| Terminal / shell | Exclusive `ADM01.QA`, PowerShell |
| Python | 3.14.11, 64-bit AMD64 |
| Tcl | Git-bundled 8.6.18; process-local PATH prerequisite |
| PyST | 0.1.4, registered external ipscan runtime; standard-library unittest backend |
| Safety switches | `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS`, `PYST_MODE` unset for the run; bytecode disabled |

Exact machine-local interpreter, PyST and Tcl paths, invocation, full log, identity JSON and result envelope are retained in the restricted Copilot session workspace as `Invoke-SwagWafOfflineQa-261228.ps1`, `swagwaf-261228-pyst.log`, `swagwaf-261228-identity.json` and `swagwaf-261228-result.json`. The public evidence below omits workstation-specific paths.

From the clean isolated candidate root, with the three switches unset and Git's Tcl directory prepended to the process PATH:

```text
<Python 3.14.11 executable> <registered ipscan/pyst.py> --no-spinner -v
```

No fuzzy selector, excluded suite, changed assertion, dependency install or environment-wide PATH change was used. The wrapper restored process environment/location in `finally` and surfaced exit 1 as a failure.

## Failure

`tests.python.test_update_dg.SafeApplyTests.test_apply_snapshots_then_mutates_once_then_reads_back`, `tests/python/test_update_dg.py:208`: expected mode decimal 384 (`0o600`), observed decimal 438 (`0o666`). The test's later snapshot-content and readback-output assertions are not reached after that assertion fails.

The actual `write_snapshot` function uses `mkdir(mode=0o700)` and `os.open(..., 0o600)` and does not explicitly configure a Windows file DACL. Do not equate POSIX mode bits to effective Windows access, remove the failure, or claim that arbitrary destinations are private.

## Synthetic ACL probe

At 08:21:33 UTC, reused the existing `Inspect-CandidateSnapshotAcl.ps1` with this exact candidate and synthetic records under Python's temporary directory. Result `swagwaf-261228-snapshot-acl.json` is retained outside Git.

| Object | Protected DACL | Rules for Everyone / Authenticated Users / Builtin Users |
|---|---|---|
| Temporary parent | Yes | None observed |
| Snapshot directory | Yes | None observed |
| Snapshot file | No; inherited | None observed |

The file reports `0o666`. No complete effective-access evaluation for other principals or arbitrary destinations was performed. Windows snapshot privacy remains **BLOCKED** pending an agreed policy and effective-access evidence; this descriptor check is not a pass. The helper removed its synthetic file, snapshot directory and temporary parent in `finally`; it completed successfully. No real configuration, credentials, AD/LDAP query, privilege change or live call was used.

## Skips and boundaries

All five cases in `test_post_deploy.py` skipped because no target was set. Their IDs and outcomes are in [offline-results.json](offline-results.json); their applicability assessment is in [README.md](README.md#five-skipped-legacy-cases). They require separate operational/security scope, and MEDIUM additionally requires the optional tiered pattern DG.

No exact-source BIG-IP compile, live traffic, backend/SIEM correlation, concurrent streams, HA, rollback, control/reset, notification or owner visual acceptance result is claimed. Older target evidence and the earlier mockup preview are not substituted.

## Documentation and evidence checks

The existing Markdown-header checker and repository public-document redactor passed on the five new/updated Markdown documents. The redactor's configured IPv4 masking rule is limited; this is not a comprehensive secret scan. New-session relative file targets exist. Exported evidence contains exactly 103 unique test IDs with the same 97/1/5 outcomes as the original run; recorded hashes match the run envelope. Git whitespace checking passed with CRLF-aware settings; candidate source, tests and examples remain unchanged.

The export/validation procedure and its machine-readable result are retained in the restricted session workspace as `Export-SwagWafQaEvidence.py` and `swagwaf-261228-docs-validation.json`. These checks did not rerun the test suite or contact any device. The global board was updated separately in place and is not included in the repository header checks.
