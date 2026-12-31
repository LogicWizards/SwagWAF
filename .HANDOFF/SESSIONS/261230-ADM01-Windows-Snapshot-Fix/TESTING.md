# Windows snapshot test record

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# ABSTRACT: Windows snapshot fix and full offline regression evidence.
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
| Handoff and next gates | [README.md](README.md) |
| Original failure and ACL limitations | [Earlier Windows test](../261228-ADM01-Windows-Regression/TESTING.md) |
| Tested behavior | [Updater tests](../../../tests/python/test_update_dg.py) |

## Final run summary

Post-merge rerun, 2026-12-30 07:15:38–07:15:52 UTC, `ADM01.QA`, Windows and Python 3.14.11: **119 discovered; 114 passed; 0 failed; 5 skipped; exit 0**. Working tree on `bugfix/261230-windows-snapshot-acl-2`, base `dev`/`UAT` `035e5f1cffd5cda49afc5cca5205ad1634b1f549` (PR #4 merge; tree identical to `6f40351`). Device switches unset; status unchanged during run. Offline only; no device acceptance.

Earlier run:

2026-12-30 06:45:51–06:46:16 UTC, `ADM01.QA`, Windows and Python 3.14.11: **119 discovered; 114 passed; 0 failed; 5 skipped; exit 0**. PyST 0.1.4 used the existing suite runner with Git's Tcl available, device switches unset and bytecode disabled. The dirty worktree status did not change during the run. The tested source is the working tree on `bugfix/261230-windows-snapshot-acl`, base `6f40351f143d30fd21b7c4831d937f36d09b4785`; it is not a committed release. The wrapper and full log are retained in the restricted session workspace.

Focused data-group unittest: **22 passed, 0 failed**, including independent Windows protected-DACL and owner/trustee checks, reuse of a private directory, rejection of an Everyone-writable directory before mutation, snapshot content/readback and explicit snapshot-only failure reporting. Before the fix, the Windows-specific descriptor assertion failed and the broad-directory case proceeded to the mock mutation instead of rejecting it.

The five live post-deploy cases were skipped; no credentials, directory query, device call, appliance compile or mutation, HTTP traffic, backend/SIEM observation, HA or rollback was performed. The prior POSIX mode assertion is retained but no POSIX or Python 3.6 runtime was tested here. Pylance syntax checks timed out; Python 3.14 imported and ran both changed files. Descriptor checks are not a complete effective-access evaluation, and trusted-parent/replacement-race limitations remain.

The earlier deployment-only PSST evidence remains [33/33 and 7/7](../261230-ADM01-Deploy-Script-QA/TESTING.md); this Python regression does not enable or validate live Apply/Restore.

The existing Markdown-header checker, configured public-document redactor, new-session relative-file link check and Git whitespace check passed. The redactor is not a comprehensive secret scan.

Terminal exception: one accidental, unrelated `Write-Output` command ran in a separate PowerShell tool instead of the assigned terminal. It did not inspect or change task data. Task commands and tests used `ADM01.QA`.
