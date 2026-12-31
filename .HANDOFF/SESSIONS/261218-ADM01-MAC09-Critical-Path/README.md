# 261218-ADM01-MAC09-Critical-Path

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261218-ADM01-MAC09-Critical-Path/README.md
# ABSTRACT: Time-critical QA-to-delivery handoff for MAC-09 on SwagWAF v0.4.1.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards - board link and metaheader fields
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA
# VERSION:  0.4.1
# ARCHITECT: JN
# TECHLEAD: JN
# SESSION-ROLE: ADM01
# STATUS:   PUSHED HANDOFF - RELEASE ACCEPTANCE OPEN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Ranked delivery actions | [FEEDBACK.md](FEEDBACK.md) |
| Evidence boundaries | [TESTING.md](TESTING.md) |
| Active project queue | [Trestle Board](../../../TRESTLEBOARD.md) |
| Live technical state | [STATE.md](../../STATE.md) |
| Prior QA reconciliation | [QA handoff processing](../261218-qa-handoff-processing/README.md) |
| Acceptance criteria | [v0.4.x acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |

## Situation

The owner reports that other public-facing applications are working behind the new iRule and that CIO/CISO stakeholders are waiting for a status. This is important operational context, but the exact deployed iRule source hash and runtime evidence are not present in the available QA record. That record tested commit `85b1c35de6da2e074a5be7291435e215052292c2` in verify-only mode on the QA standby; it explicitly records no rule attachment or config sync.

The existing offline regression on that candidate discovered 65 tests: 59 passed, one failed on the Windows snapshot-permission assertion, and five post-deploy checks were skipped. The candidate compiled with positive and negative controls, but compile is not runtime or release acceptance.

## Handoff boundary

This session gives MAC-09 a prioritized implementation and evidence checklist. It does not change the iRule, authorize device access, authorize config sync, authorize production deployment, or declare the current candidate accepted. The age-encrypted Gist bridge is paused and is not a v0.4.1 delivery dependency.
