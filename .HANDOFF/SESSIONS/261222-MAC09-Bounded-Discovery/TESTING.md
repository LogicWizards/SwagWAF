# SwagWAF bounded-discovery test record

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Bounded-Discovery/TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Local regression results and unverified device behavior.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.1-rc.261222.2
# TARGET:   SwagWAF v0.4.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| Working identity, owner actions and tester checklist | [README.md](README.md) |
| Acceptance and open gates | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |

## Local results

The authorized BASHER terminal ran the registered PyST v0.1.4 runtime on macOS with Python 3.14.3 and device switches unset. The initial focused regression before the source change produced seven expected failures, including the previously invisible old block; the focused run after implementation passed 70 tests before the final added immediate-creation regression. The final complete run was:

```sh
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
```

Result: **96 discovered, 91 passed, zero failed, five skipped; exit 0**. The added coverage exercises a pre-existing untouched block, 32- and 33-entry boundaries, wrong-type and malformed groups, missing and empty inventory diagnostics, group growth, read failure and search cleanup, existing-index fallback, all three cross-VIP preferences, five-second retry gating, immediate block-creation scans, unchanged remaining block lifetime, and peer expiry between lookup and remaining-time check. The prior unconfigured-group reproduction remains a test. Five skipped device tests are not passes.

An independent read-only review of the initial working change identified a missing peer-expiry race test. The subsequent change rechecks the peer's remaining lifetime and the new local regression covers expiry between lookup and that check. Expiry after the recheck can still race with a warning or global action; appliance behavior and a review of the final committed source remain open.

The tested source was an uncommitted working file with SHA-256 `4fc38aa052e666079eb436cbad95a4145452f4c2f28d14520447542cc502abbb`; the marker and revision are `0.4.1-rc.261222.2`. A committed blob, post-commit rerun, independent Windows run, target compile, device behavior, HA, SIEM and performance evidence remain outstanding. The stub's synthetic iteration and timers do not prove appliance atomicity or lifetime behavior.

The Markdown header check passed all seven changed documents after correcting the two new fenced headers. The public-document redactor dry-run reported zero replacements in those seven files; its rules are not a complete privacy scan. A multiline bridge call initially returned no output, so its result was not counted; BASHER was reinitialized and successfully probed before the successful dry-run. This does not establish that the bridge reduced approval prompts.
