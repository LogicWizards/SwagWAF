# MAC-09 feedback: v0.4.1 checkpoint

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-v041-Review/FEEDBACK.md
# ABSTRACT: Prioritized delivery follow-up after the Windows review cycle.
# CREATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards
# VERSION:  0.4.0.3
# STATUS:   DEVELOPMENT FEEDBACK
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Review | [README.md](README.md) |
| Regression evidence | [TESTING.md](TESTING.md) |
| Cross-VIP design | [Decision-42](../../DESIGN.md#decision-42-cross-vip-block-preference) |
| Device test plan | [testing-v04-device.md](../../../docs/testing-v04-device.md) |

## Next iteration

1. **Preserve the exact candidate identity.** Commit `08aac8a` was reviewed and rerun. A separate local review branch adds only the `0.4.0.3` iRule metadata bump; it is not an accepted or deployed build. Carry forward the source identity and review that bump before integration.
2. **Resolve the cross-VIP discovery gap.** An untouched pre-existing local block can remain invisible to the new index; a global response or warning may be delayed. Do not treat absence of a warning as proof that no other VIP is blocked. Record the approved disposition and test the selected behavior.
3. **Reconcile the decision-number collision.** The delivery branch's cross-VIP preference and the separate design branch's agent-workflow decision both use Decision-42. Preserve their content and repair identifiers and incoming links during integration rather than silently dropping either decision.
4. **Validate timer semantics on the target after authorization.** Include already-collected and overlapping requests, actual remaining timeout versus lifetime, expiry, retry body/header agreement, shared/global state, mirroring and the documented exceptions. The Tcl stub's exclusive `table add` does not model access-time refresh for an already existing entry; F5's [table reference](https://clouddocs.f5.com/api/irules/table.html) documents `-notouch` and describes expiry as the earlier of timeout and lifetime. Determine on the target whether a repeated add can make the reported timeout differ from actual fixed-lifetime expiry; this is a hypothesis, not a confirmed device defect.
5. **Keep the Windows snapshot issue assigned to the Windows agent.** The full Windows regression remains red on a POSIX mode assertion; effective ACLs have not been tested. Do not weaken the test or claim verified snapshot protection.
6. **Close the remaining release gates.** Complete scoped reset/control and other open acceptance work, rerun the complete suite against the final exact source, obtain independent review and tester handback, and separately authorize any device, runtime, rollback or deployment activity.
