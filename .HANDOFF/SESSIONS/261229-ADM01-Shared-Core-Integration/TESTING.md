# Shared core integration verification

```
# --------------------------------------------------------------------------
# NOTES: TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline package, plan, source parity and safety-gate evidence.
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
| Delivery handoff | [README.md](README.md) |
| Package test runner | [Test-SwagWafStandalone.ps1](../../../deploy/Test-SwagWafStandalone.ps1) |
| Package contract | [Standalone deployment README](../../../deploy/README.md) |

## Results

- **SwagWAF PSST: 7 passed, zero failed, zero skipped.** The real bundle used the locally committed A2M8-F5 blob. The manifest commit/hash, candidate-bound plan, preserved records, invalid settings, dependency tampering and disabled live-write gates were checked.
- **A2M8-F5 PSST: 24 passed, zero failed, zero skipped.** The 20 promoted function bodies matched the original source after newline normalization; their metadata shape was verified independently of actual AutoDoc ingestion.
- No live device, credentials, directory query or traffic. These synthetic tests do not resolve target interoperability, authoritative consumers, HA, snapshot effective privacy, cleanup, the Windows full-suite failure or five pending live canary cases.
