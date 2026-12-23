# SwagWAF independent QA: test record

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261216-acceptance-discovery-gap-analysis/TESTING.md
# ABSTRACT: Independent compile and regression evidence for the QA handoff.
# CREATED:  261218 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# --------------------------------------------------------------------------
```

## Candidate

Branch `feature/v0.4-policy-control`; source commit `85b1c35de6da2e074a5be7291435e215052292c2`; iRule git blob SHA-256 `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`. The Windows checkout had CRLF line endings; the device check used the git blob.

## Results

| Check | Result | Boundary |
|---|---|---|
| Verify-only device compilation, 261218 00:14 | PASS; candidate and positive control compiled; malformed-syntax, unknown-command and `dict` controls were rejected | QA standby reported In Sync before and after; each temporary rule readback returned 404. No attachment or config sync. |
| Full PyST regression, 261218 00:18 | FAIL; 65 discovered, 59 passed, one failed, five skipped, exit 1 | Python 3.14.11, Tcl 8.6.18, PyST 0.1.4 on Windows; all 41 iRule Tcl stub tests passed. |
| Windows snapshot test | FAIL; expected `0o600`, observed `0o666` | POSIX mode bits do not establish the Windows ACL; effective owner-only access was not verified. |
| Post-deploy cases | NOT-RUN; five skipped | Candidate was not attached to an approved QA VIP. |
| Runtime, backend, SIEM, HA failover and rollback | NOT-RUN | Device compile and local stubs do not prove these outcomes. |

Regression command from the repo root: `python <ipscan>/pyst.py -v --no-spinner`, with Git for Windows Tcl on PATH and device-test switches unset. Raw device and test output is retained as restricted tester evidence, not in this repository.

The [QA handoff](README.md#delivery-handoff-261218) contains the owner decisions, requested fixes and next steps. Compilation is not acceptance or production approval.
