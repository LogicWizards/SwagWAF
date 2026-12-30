# Coordination design and delivery handoff

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Coordination decisions and next SwagWAF tool-integration handoff.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: DESIGN WRAP; DELIVERY NEXT; NOT PUSHED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current SwagWAF state | [STATE.md](../../STATE.md) |
| Existing deployment ownership and safety contract | [Decision-44](../../DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Prior offline delivery and limitations | [Standalone delivery handoff](../261229-ADM01-Standalone-Delivery/README.md) |
| Deployment CLI | [Deployment README](../../../deploy/README.md) |
| Existing simulation-only dashboard | [Dashboard README](../../../dashboard/README.md) |
| Session verification | [TESTING.md](TESTING.md) |
| Proposed workspace coordination protocol | [TRESTLEBOARD draft](https://github.com/wwwizards/ai-labs/blob/contrib/261222JN-artifact-identity-handoff-drift/observations/patterns/whitepapers/drafts/TRESTLEBOARD-Protocol.md) (to-be: local draft, not published) |

## Situation

The owner requested a local design wrap and a return to SwagWAF tool integration, with reusable behavior aimed at the F5 toolkit and v0.4 library. The standalone product CLI and shared F5 adapter already meet the offline checkpoint in the previous session. Live Apply and Restore remain disabled.

## Background

The workspace board is a coordination view; this project's `.HANDOFF/STATE.md` remains the current project state and session records preserve evidence. Read the relevant board after handoff and before wrap, refresh a lingering session daily, and update earlier for significant blockers, priorities or work at risk of loss. Preserve completed outcomes and evidence before reducing board detail; retain completed links until the owner removes them, and do not expire parked projects automatically.

The workspace board's canonical filename is now `TRESTLEBOARD.md`; `TRESTLE-BOARD.md` and `BOARD.md` remain compatibility links. This does not mandate renaming this project's existing board during active delivery.

## Assessment

The existing ownership split remains unchanged: SwagWAF owns product-specific mapping and standalone packaging; the F5 v0.4 library owns reusable operations; the selected dashboard/toolkit repository owns its UI and eventual server-side adapter. The dashboard's exported JSON is explicitly non-executable simulation data, while the CLI's offline `Plan` action accepts a separate flat settings object plus protected state and an exact candidate. They are not interchangeable, and converting a sample must not authorize or initiate a device operation.

No device, credential, directory, IIS, network traffic, push, merge or deployment action was performed in this design round. The five live canary tests, the Windows snapshot failure, authoritative consumer coverage, device interoperability and other release gates remain open.

## Recommendation

1. Begin a separate bounded delivery session from this local checkpoint. Reuse the pinned generic library and existing standalone tests; do not duplicate the F5 engine.
2. Select an offline integration slice that connects real, validated product inputs to the existing plan contract while keeping sample UI data explicitly non-executable. Test invalid scope, unsupported or deleting values, candidate identity and record/attachment preservation.
3. Keep dashboard relocation and its server-side adapter in the approved destination repository; do not move the whole SwagWAF branch or turn the simulation into a live backend.
4. Keep Apply and Restore disabled until authoritative consumer discovery and target interoperability are verified and the separately approved live change and recovery scope is in place. No directory queries without explicit approval for each query.
5. Review and publish each repository only under its own owner approval. Do not treat this local design commit as a push or release.
