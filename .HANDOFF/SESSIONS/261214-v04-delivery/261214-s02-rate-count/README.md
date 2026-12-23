# Session: v0.4.x rate-count checkpoint

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Local same-millisecond counting fix and exception-policy decision.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

The owner approved sparse per-VIP setting overrides and an optional separate
per-VIP IP data group for source exceptions. Its name, record schema,
precedence, and refresh behavior remain open.

## Background

The prior rate-counter implementation used a timestamp as a table key with a
constant value. Multiple requests during one millisecond could replace the same
entry and be undercounted.

## Assessment

A focused local Tcl-stub test reproduced the undercount before the fix. The
candidate now increments a count per timestamp; local tests cover counting
and removal of expired timestamp entries. BIG-IP table behavior, expiry,
concurrency, and performance remain unverified. The threshold check and
increment remain separate operations, so concurrent requests can race.

The complete offline PyST run used Python 3.14.3 and PyST 0.1.4: 16 tests
discovered, 11 passed, zero failed or errored, five device tests skipped,
exit status 0. The exact local command and test IDs are retained in the session
workspace. No appliance was queried and no independent review was completed.

The [acceptance matrix](../../../ACCEPTANCE-v0.4.x.md) records the remaining work.
This checkpoint is not code-complete, QA-validated, or approved for deployment.

## Recommendation

Finish approved policy slices and obtain decisions for unresolved behavior.
Have the separately authorized device tester validate the exact candidate,
including table timing, concurrent traffic, HA, rollback, and performance.
