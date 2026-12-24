# ADM01 final Windows run summary

```text
# --------------------------------------------------------------------------
# NOTES:    261221-ADM01-Canary-Receive/TESTING.md
# ABSTRACT: Exact candidate regression, permissions probe and publication checks.
# CREATED:  261221 BY: Joe Negron - LogicWizards
# STATUS:   78 PASS; 1 FAIL; 5 SKIPPED; DEVICE CASES BLOCKED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Findings and next actions | [README.md](README.md) |
| MAC-09 results | [Delivery TESTING.md](../261222-MAC09-Canary/TESTING.md) |

## Final run

Windows Python 3.14.11, PyST 0.1.4, Tcl 8.6.18. From the clean review worktree at documentation tip `00ddf0c`, source/tests unchanged from `d47507b5ebfa13063d3b6b356f731560a2c8d762`, ran the registered external `ipscan/pyst.py --no-spinner` with bytecode disabled and `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS`, `PYST_MODE` unset. No dependency changes.

84 discovered, 78 passed, one failed, five post-deploy skipped, exit 1, approximately 7.18 seconds. All 60 iRule stub cases passed. The only failure is `test_apply_snapshots_then_mutates_once_then_reads_back` at `test_update_dg.py:208`: Windows returns mode decimal 438 (`0o666`), expected decimal 384 (`0o600`). MAC-09's 79-pass result is not reproduced on Windows. No assertion was changed.

LF-normalized checkout source hash is `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`, matching the delivery handback. The source is ASCII, so UTF-8 normalization changes CRLF only. Git source/test diff between requested source commit and documentation tip is empty.

## Synthetic Windows DACL probe

Called the actual `write_snapshot` function with synthetic records under Python's temporary-directory location. Inspected local file/directory security descriptors without directory-service queries. Parent and snapshot directory DACLs are protected; the file DACL is inherited, with no ACEs for Everyone (`S-1-1-0`), Authenticated Users (`S-1-5-11`) or Builtin Users (`S-1-5-32-545`) on the three inspected objects.

This establishes local descriptor observations, not full effective access or privacy for arbitrary snapshot destinations. The first probe used an incorrect fixture shape and failed; corrected to the function's dictionary input and reran successfully. Successful fixture files/directories were removed. No real configuration records or credentials were used.

## Publication and device boundary

The final complete delivery STATE, acceptance matrix and two canary session documents each passed the public-document redactor dry-run with zero replacements, closing MAC-09's denied final-scan gap for those rules. No files were rewritten by the scan.

Latest collected attached source lacks the candidate marker and setting. One benign canary-root request returned HTTP 200 without the marker, using certificate-verification bypass. No active enforcement, data-group mutation, compile, HA, rollback, cleanup or SIEM receipt test ran. Device cases remain BLOCKED, not counted as passed.
