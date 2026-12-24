# ADM01 v0.4.1 development checkpoint review

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-v041-Review/README.md
# ABSTRACT: Independent Windows review of the timer and cross-VIP checkpoint.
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
| Acceptance evidence | [ACCEPTANCE-v0.4.x.md](../../ACCEPTANCE-v0.4.x.md) |
| MAC-09 checkpoint | [Timer implementation](../261218-MAC09-iRule-Timers/README.md) |
| Review evidence | [TESTING.md](TESTING.md) |
| Delivery feedback | [FEEDBACK.md](FEEDBACK.md) |

## Situation

MAC-09 published development commit `08aac8a1ab19440252dde06bdc3acc990606faa2`, implementing fixed timer and cross-VIP preference changes and updating their specification and test plans. ADM01 reviewed it and reran the complete offline suite on Windows. The source checkpoint header was incremented from `0.4.0.2` to `0.4.0.3`; this is not a release, tag, deployment or acceptance.

## Background

The delivery branch was fast-forwarded to the published commit in a separate worktree. The original checkout's uncommitted changes were left untouched. MAC-09 reported 76 passed and five device tests skipped on macOS. The previously compiled BIG-IP source was an earlier candidate, not this checkpoint.

## Assessment

On Windows, both the unchanged delivery commit and the header-only `0.4.0.3` checkpoint produced 75 passes, one failure and five post-deploy skips. All 57 local iRule stub tests passed. The failure is the existing snapshot test's POSIX mode assertion; it does not establish the Windows ACL. [TESTING.md](TESTING.md) records hashes and limits.

The new source implements shared and per-VIP `WARN_ONLY`, `LOCAL_ONLY` and `GLOBAL` settings and remaining retry responses in the local stubs. The known untouched-pre-existing-block indexing gap remains open. Compilation and actual table, concurrency, high-availability and HTTP behavior on BIG-IP have not been verified for this candidate.

Both active branches independently assigned Decision-42 to different topics: the delivery branch uses it for cross-VIP preferences, while the [design branch](https://github.com/LogicWizards/SwagWAF/blob/00a8acd/.HANDOFF/DESIGN.md#decision-42-project-agent-instructions-and-work-ownership) uses it for agent workflow. Preserve both decisions and reconcile identifiers and links before combining the branches.

## Recommendation

MAC-09 should use [FEEDBACK.md](FEEDBACK.md) for the next iteration. Keep Windows snapshot access with the Windows agent as directed; do not treat the mode assertion as an ACL test or weaken it without an approved replacement. Resolve or explicitly disposition the cross-VIP discovery gap, obtain final independent review and separately authorize target checks. Do not equate this local build-number bump with release readiness.
