# SwagWAF anonymous-canary local test record

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Canary/TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Local marker regression and independent review evidence.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Tester checklist and blockers | [README.md](README.md) |
| Acceptance evidence | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |

## Local results

From the repository root in the authorized BASHER terminal, Python 3.14.3 and the registered PyST v0.1.4 runtime:

```text
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
```

PyST reported **84 discovered, 79 passed, zero failed, five skipped; exit 0** both before and after source and tests were committed as `d47507b5ebfa13063d3b6b356f731560a2c8d762`. Before the post-commit rerun, Git showed no changes to the iRule or marker tests and the iRule SHA-256 was `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`. The five skipped post-deploy tests require a separately authorized target. The tests use local Tcl stubs and mocked data-group behavior; they do not prove BIG-IP compile, device timing, concurrent streams, HA, SIEM or rollback.

The initial independent marker review found the opt-in could remain cached after removal on an existing connection. The implementation now reads that setting per request and a local regression covers enablement, disablement, invalid value and removal before the normal settings-cache expiry. The same reviewer found no significant issues in the revised marker patch before commit. This narrow follow-up is not an independent review of the final release commit.

The public-document redactor dry-run on an earlier draft reported zero replacements in the four handoff documents; the final edits were not rechecked because the follow-up tool call was denied. This IPv4-oriented check is not a complete privacy or secret review.
