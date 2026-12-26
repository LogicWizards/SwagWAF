# Merge reconciliation test record

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Local test evidence and independent validation limits.
# CREATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - initial results
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

| Purpose | Document |
|---|---|
| Identity, prerequisites, cases and return | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Session context | [README.md](README.md) |

## Results

On macOS, the authorized BASHER terminal ran the registered PyST v0.1.4 runtime with Python 3.14.3 and Tcl 9.0.3 against the uncommitted working tree with device switches unset:

```sh
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
```

**103 discovered; 98 passed, zero failed, five device-dependent tests skipped; exit 0.** The focused iRule selection before the final interaction test passed 78 tests. Python syntax validation reported no errors. The test inputs include both earlier discovery regressions and fixed-window timer regressions, plus a case where an expired violation update must not trigger discovery or a global block.

The working iRule revision/marker is `0.4.1-rc.261224.1`; its SHA-256 is `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. This identifies the local working source, not a committed blob or deployed device. The owner-reviewed merge source had different bytes and embedded conflict markers. No independent review of the final source, post-commit rerun, Windows run, device compile, traffic, SIEM, HA, rollback or visual approval is claimed. Five skips are not passes; see the handoff for required results.

The Markdown header check passed the changed documents after adding the missing version field to the acceptance matrix. The public-document redactor dry-run reported zero replacements in the eleven changed documents; that ruleset is not a complete privacy scan.
