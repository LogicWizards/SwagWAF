# Fixed-Window Timer Review Handoff

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# ABSTRACT: Owner-authorized review wrap for the SwagWAF timer candidate.
# CREATED:  261223 BY: Joe Negron - LogicWizards
# STATUS:   REVIEW BRANCH PUBLISHED; TESTS NOT RUN
# BRANCH:   design/261218-age-gist-bridge
# TARGET:   SwagWAF v0.4.1 (draft)
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current project state | [STATE.md](../../STATE.md) |
| Timer decision | [DESIGN.md, Decision-40](../../DESIGN.md#decision-40-timers-and-reset-scope) |
| Acceptance evidence | [Acceptance-Criterion-18 [AC-18]](../../ACCEPTANCE-v0.4.x.md) |
| Test execution record | [TESTING.md](TESTING.md) |
| Implementation | [SwagWAF iRule](../../../src/iRule-SwagWAF.tcl) |
| Focused regressions | [VIP isolation tests](../../../tests/python/test_irule_vip_isolation.py) |

## Situation

The owner requested that the existing SwagWAF timer work be wrapped and pushed for review. Commit `6b248f0` is published on `design/261218-age-gist-bridge`, and the branch is confirmed up to date with origin. The owner will review and handle any later integration into a release branch and PR to DEV.

## Background

Decision-40 selects a violation window fixed from its first violation, a block expiry fixed from the initial block, and actual remaining seconds for `retry_after` and `Retry-After`. Explicit reset scopes are part of the broader decision but are not implemented by this timer-only change; the IP-only cross-VIP contract remains unresolved.

## Assessment

The candidate changes `src/iRule-SwagWAF.tcl` to initialize violation and block timers without renewing them on later events, update existing violation state without silently recreating expired state, and derive retry values from the remaining block timeout. The focused Python/Tcl-stub tests add expiry and retry regressions. These changes are review material only: no test suite ran, and no BIG-IP compile, runtime, traffic, concurrency, HA, or performance behavior was verified.

The edits originated as exploratory assistant work in an earlier session. The owner has now explicitly authorized publication of this scoped review package; this does not accept the candidate for release or authorize device activity.

The required public-document redactor dry-run could not be executed because the authorized terminal remained unresponsive. The new handoff text was manually reviewed; no credentials or network addresses were added.

## Scope and exclusions

Included: `src/iRule-SwagWAF.tcl`, `tests/python/test_irule_vip_isolation.py`, and the related handoff/status evidence.

Excluded: the unrelated `examples/redaction/README.md` TODO hunk and all untracked QA helper/credential artifacts. No credentials, device configuration, production traffic, or live F5 operation are included.

## Recommendation

Review the published branch before any integration. Run focused and full offline regressions against the exact reviewed commit, then independently verify target Tcl compatibility and timer behavior under separately authorized QA. Keep explicit reset semantics, acceptance, and release/deployment gates open.
