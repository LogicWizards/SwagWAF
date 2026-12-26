# SwagWAF merge reconciliation handoff

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Owner-approved reconciliation and independent regression handback.
# CREATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - initial handback
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

| Purpose | Document |
|---|---|
| Warm/cold agent bootstrap and requested return | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Commands, results and limits | [TESTING.md](TESTING.md) |
| Acceptance and device cases | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md), [device handoff](../../../docs/testing-v04-device.md) |

## Situation and background

Owner-reviewed merge `81611e56ccf074b49cb80230c5bdbc9b4fbec564` was published to `dev`, but its committed iRule, tests and state document contained conflict markers. The owner explicitly authorized reconciling both sides; no merge, branch deletion, commit, push or device action was performed in this session. The work is isolated on `bugfix/v041-merged-conflict-reconciliation` from that merge.

## Assessment and recommendation

The reconciliation retains bounded cross-VIP discovery and the timer branch's non-touching, must-exist violation updates and explicit expired-state error. It retains `WARN_ONLY` as the selected canary preference, plus `LOCAL_ONLY` and `GLOBAL` controls, and adds a local interaction test. The complete local suite is **103 discovered, 98 passed, five skipped, zero failed; exit 0**. Tcl stubs do not establish device behavior. The [testing record](TESTING.md) identifies source bytes and open evidence.

Review the working changes in GitKraken or GitLens. After owner approval, commit and publish the reviewed branch; verify the source blob, rerun against the committed candidate, and update the handback with the actual commit and test evidence. ADM01 should not deploy an uncommitted working tree or treat historical candidate tests as proof of the new source.

The state document's compact lists and near-top relations support scanning, but the committed version included conflict markers, duplicated/stale entries and a misleading decision heading. Conflict markers were removed, current facts placed first, and the decision title clarified while preserving historical entries. The 200–300-line target is now explicit in local agent instructions and protocol as a soft target; necessary evidence must not be dropped. The likely upstream protocol is [5-star-thumbprint.md](https://github.com/wwwizards/ai-labs/blob/main/.HANDOFF/.PROTOCOL/5-star-thumbprint.md) (remote path inferred, not verified); its local copy currently contains conflict markers, so do not treat it as a clean canonical reference. Upstream changes require separate authorization and its amendment process.
