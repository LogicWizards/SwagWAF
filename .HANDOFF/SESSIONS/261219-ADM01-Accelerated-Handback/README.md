# MAC-09 accelerated delivery handback

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-Accelerated-Handback/README.md
# ABSTRACT: Release-focused direction for the next SwagWAF v0.4.1 iteration.
# CREATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards
# STATUS:   OWNER REVIEW AND DEVICE AUTHORIZATION REQUIRED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current state | [STATE.md](../../STATE.md) |
| Detailed review feedback | [FEEDBACK.md](../261219-ADM01-v041-Review/FEEDBACK.md) |
| Windows recheck | [TESTING.md](../261219-ADM01-Regression-Recheck/TESTING.md) |
| QA device plan | [testing-v04-device.md](../../../docs/testing-v04-device.md) |

## Critical path

1. **MAC-09: freeze a candidate and hand it back.** Start from published delivery commit `08aac8a`; change it only for an identified release blocker. Return the exact commit, Git-blob SHA-256, offline results, known limits, and rollback notes. The separate review branch's `0.4.0.3` source change is header-only; it is not already part of `08aac8a`.
2. **Do not reopen the mode decision.** The owner selected `WARN_ONLY`. An untouched pre-existing block may not be indexed immediately, so warnings can be delayed or absent. Present that limitation for explicit owner disposition; do not silently claim it is fixed or that missing warnings prove no overlap.
3. **Keep release scope decision-ready.** Scoped reset/control and notifications remain unfinished. Identify what is essential versus what could be deferred, but do not assume the owner has approved any deferral. The Windows snapshot assertion concerns the separate data-group updater; its ACL is unverified and Windows handling remains with the Windows agent.
4. **ADM01: prepare the isolated QA canary in parallel.** After separate authorization, compile and exercise the exact frozen candidate against the approved test VIP and backend. Check basic traffic, block and violation expiry, and retry headers; use the approved synthetic sources, stop conditions, and rollback. Cross-VIP behavior requires two isolated VIPs.
5. **Return a decision, not an open-ended iteration.** Report candidate identity, per-check pass/fail/blocked, remaining limitations, and rollback readiness. The owner decides any scope deferral, risk acceptance and production promotion. Device activity, DNS changes and HA sync require their own authorization.

The prior feedback contains broader follow-up items, including the duplicate Decision-42 identifiers and a potential timer-semantic discrepancy to investigate on the target. Preserve those findings; do not allow documentation renumbering or unapproved new features to displace the immediate candidate handback.
