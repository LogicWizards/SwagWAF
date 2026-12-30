# Consolidated dependency verification

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline package, shared library and compatibility verification.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Session handoff | [README.md](README.md) |
| Test runner | [Test-SwagWafStandalone.ps1](../../../deploy/Test-SwagWafStandalone.ps1) |
| Tests | [Standalone.Tests.ps1](../../../deploy/tests/Standalone.Tests.ps1) |

## Results

- **SwagWAF PSST 7/7:** package construction from the committed API blob, manifest and digest pin, plan behavior, tamper rejection and disabled live mutation. Repeated successfully after the toolkit checkout rename.
- **Toolkit PSST 33/33; automation PSST 28/28:** synthetic shared-library and compatibility tests. Source inventory found all 34 API and two DNS functions; actual AutoDoc ingestion is unverified.
- **v0.3 wizard only: 12 passed:** synthetic inputs stopped at a forced missing-config sentinel, not a full CLI or device test.
- No live F5, DNS or AD query, traffic, sync, HA or recovery validation occurred; this evidence is not device or release acceptance.
