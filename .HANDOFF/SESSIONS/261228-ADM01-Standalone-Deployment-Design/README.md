# Standalone SwagWAF deployment design wrap

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Approved ownership split and self-handoff for standalone delivery.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: DESIGN WRAPPED LOCALLY; DELIVERY NEXT; NOT PUSHED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Durable accepted contract | [Decision-44](../../DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Self-bootstrap for delivery | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Design validation and evidence limits | [TESTING.md](TESTING.md) |
| Current state | [STATE.md](../../STATE.md) |
| Existing GUI source, pending relocation | [Dashboard README](../../../dashboard/README.md) |
| Five live cases and required observations | [Tests README](../../../tests/README.md) |
| Existing generic engine and offline runner | [F5 object-core handoff](https://dev.azure.com/FITCloudServices/Automation/_git/F5?path=/.HANDOFF/f5-ps-toolkit/sessions/261222-object-mvp/README.md&version=GBdev) (to-be: local changes not verified published) |
| Toolkit's integration record | [a2m8-f5 state](https://github.com/LogicWizards/a2m8-f5/blob/main/.HANDOFF/STATE.md) |

## Situation

The owner approved the deployment-script contract and requested a design wrap/local commit, followed by a self-handoff to a feature delivery round. This session is documentation-only. It starts from sandbox commit `4b4dceebdda25bedc1cbab93cb416995a3b25104` on `design/261228-standalone-deployment-contract`. The next branch is `feature/261228-standalone-canary-deployment`, created at the design wrap commit.

## Background

Local dev exists at `a57b50b`, equal to the locally fetched origin/dev at the last inspection. Its iRule blob equals the sandbox branch's; the sandbox already includes overnight QA commit `8d96489` and the strengthened five live tests. No integration merge is required to begin. The original design branch's owner-committed helpers remain separately preserved; do not merge its old source or credential result wholesale.

The GUI is still simulation-only. Its local preview, JSON export and deployment-copy hashes were validated in the closed sandbox session. No backend or live deployment is wired. The generic F5 object core has injected state/write operations and offline tests; existing helpers are not a finished standalone deployment CLI.

## Assessment and accepted design

| Boundary | Ownership |
|---|---|
| SwagWAF | Standalone release/deployment CLI, exact candidate selection, policy/artifact mapping and product tests |
| Generic F5 v0.4 library | Shared transport, discover/plan/apply/readback/restore, attachment/record preservation and recovery |
| Toolkit/dashboard repository | UI assets and server-side adapter consuming the same operations |

Standalone users need no dashboard/full toolkit installation. Ship a pinned minimal dependency reproducibly; do not create a second engine or rely on the owner's sibling directory layout. Preserve the generic library's existing helpers and frozen callers; extending them requires their repository's own regression and handoff.

The first CLI transport is credential-aware SSH/SCP/TMSH. Approved credential helpers supply secrets in memory; do not pass passwords in process arguments or persist/log them. Verify host identity. Candidate/hash, target/VIP, exact intended records and attachment diff bind the plan. Apply is explicit and verifies readback; ambiguous writes stop for reconciliation. Restore uses the original-state/absence receipt. No automatic sync or broad runtime reset.

The owner reports one canary VIP/one attached iRule and accepts preservation to test the recovery algorithm. Existing cache is not authoritative live state. QA and other multi-rule clusters share DGs: inspect consumers and preserve unrelated records/older behavior. A same-name rule or shared DG update is not automatically VIP-local.

## Recommendation and delivery order

1. Start the new feature branch from this wrap using [AutoExec](AutoExec.Bot.md); do not reopen the closed sandbox or historical design sessions.
2. Implement the standalone SwagWAF wrapper and pinned generic dependency contract; reuse the F5 object core rather than implementing another engine.
3. Test plan/apply/readback/restore offline, including absent/existing objects, shared consumers, attachment order, record preservation, drift, partial/ambiguous failure and recovery.
4. Obtain explicit live discovery/credential and change/traffic scope; only then reconcile the canary, deploy/read back, run clean preflight and the five observer-backed cases, and verify recovery/control health.
5. Record the full regression separately, retaining the Windows snapshot failure and other release blockers.
6. Relocate dashboard-only paths to an approved destination branch in a separate repository session; wire its backend to the proven callable contract later.

## Scope and stop boundary

No runtime code, source/test logic, credentials, device state, IIS configuration, remote refs, old sessions or other worktrees changed in this design round. No push/merge or release approval. The final UI destination, dependency package/version and exact live operational checklist are unfinished delivery gates. Stop and ask the owner on any issue; do not improvise a terminal, transport, backup policy or success claim.
