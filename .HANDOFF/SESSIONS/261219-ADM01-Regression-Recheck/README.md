# ADM01 regression recheck

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-Regression-Recheck/README.md
# ABSTRACT: Recheck the published SwagWAF development handoff on Windows.
# CREATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards
# VERSION:  0.4.0.3
# TARGET:   SwagWAF v0.4.1 (draft)
# STATUS:   REVIEW - NOT ACCEPTED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current state | [STATE.md](../../STATE.md) |
| Rerun results | [TESTING.md](TESTING.md) |
| Previous independent review | [261219 review](../261219-ADM01-v041-Review/README.md) |
| MAC-09 follow-up | [Review feedback](../261219-ADM01-v041-Review/FEEDBACK.md) |

## Situation and background

The owner requested another pull and the same regression against MAC-09's development handoff. Fetch and pull confirmed that `origin/feature/v0.4-policy-control` remains at `08aac8a`; there are no newer delivery commits since the preceding review. The published commit, not the local metadata-bumped review candidate, was tested.

## Assessment

Windows PyST again found **75 passed, one failed and five skipped** out of 81 tests; all 57 iRule Tcl-stub tests passed. This is unchanged from the previous independent rerun. The one failure is the existing snapshot POSIX mode assertion, not a verified Windows access-control failure. The five skipped post-deploy checks require separate authorization.

Relative to the older Windows run on `85b1c35`, the suite grew from 65 to 81 tests and passing tests increased from 59 to 75, with one failure and five skips in both runs. The added coverage exercises timer and cross-VIP behavior locally, but does not establish target behavior. The untouched-pre-existing-block discovery gap, device validation and the Decision-42 numbering collision between delivery and design branches remain open.

## Recommendation

Continue the existing [MAC-09 feedback](../261219-ADM01-v041-Review/FEEDBACK.md). Do not report the candidate as device-validated or release-ready. The prior local `0.4.0.3` build-header bump is unchanged, and no deployment or device interaction occurred during this recheck.
