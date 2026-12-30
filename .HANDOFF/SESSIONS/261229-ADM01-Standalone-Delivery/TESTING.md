# Standalone deployment offline testing

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Final offline PSST/PyST results and explicit live blockers.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Final offline results, 261229

| Scope | Command | Result |
|---|---|---|
| Shared F5 core/SSH | `pwsh -File pwsh\Test-F5Standalone.ps1 -ResultPath <private-result.json>` | **24 passed, zero failed/skipped**; final conservative-guard run at 03:56 |
| SwagWAF bundle/plan | `pwsh -File deploy\Test-SwagWafStandalone.ps1 -F5Repository <f5-repo> -ResultPath <private-result.json>` | **7 passed, zero failed/skipped**; final run at 03:58 |
| Existing focused canary client | Registered ipscan PyST `--no-spinner -v post deploy`, device opt-ins unset | **13 passed, zero failed, five live skips**, exit 0 |

The F5 tests use synthetic state and cover the existing 18 object-core cases plus six SSH/serialization/consumer/host-key cases. The SwagWAF tests package the exact committed F5 Git blob, exercise a real committed candidate plan, preserve records/attachment replacement, reject invalid settings and wrong library hashes, and prove live actions require opt-in while apply/restore remain disabled even with opt-in.

The initial F5 run found closure scope and .NET compiler-reference errors; fixed after explicit owner direction. A later F5 review found literal Tcl scanning could miss dynamic consumer references; owner approved the conservative guard and its test. The initial local F5 wrap missed two staged documents due to `.HANDOFF` versus tracked `.handoff` casing; owner approved inspection and manifest correction.

The initial product plan test found the source marker did not occur as one combined HTTP-header literal. After owner approval, the CLI checks the exact separate Tcl header-insertion expression, retaining the original revision and SHA-256 checks. A later invalid-settings fixture was updated with explicit replacement after the new attachment guard blocked it; owner approved and final results pass.

## Not validated

- No SSH/TMSH connection, credentials, actual device inventory, target compile/write/readback, automatic sync/save, runtime-state reset, backend/SIEM observation or live recovery.
- No complete current-candidate Windows regression in this round; earlier full run is **97 passed, one failed, five skipped**, with the snapshot mode failure unresolved.
- No proof of complete BIG-IP data-group consumers, all HA members, actual TMSH output formats, effective checkpoint ACL, temporary-file cleanup, or release/production acceptance.
- No shared/global/IP group deployment, target fixture creation, dashboard relocation/backend or live write. Apply/restore intentionally fail before credential acquisition.
- Local F5 commits `b4d5ec9` and `5af7168` and the SwagWAF feature commit are not pushed; their remote links are to-be. Package dependency licensing/public distribution remains pending.

Private test result files are outside Git. Existing Git/header/redactor/link/whitespace checks cover the directly changed SwagWAF files before local commit.
