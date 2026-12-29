# Consolidated v0.4 dependency integration

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Pin the consolidated toolkit API for the standalone package.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: OFFLINE ONLY; LIVE MUTATION DISABLED
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current project state | [STATE.md](../../STATE.md) |
| Standalone package | [Deployment README](../../../deploy/README.md) |
| Offline results | [TESTING.md](TESTING.md) |
| Previous object-only integration | [Prior handoff](../261229-ADM01-Shared-Core-Integration/README.md) |
| Toolkit consolidation | [A2M8-F5 handoff](https://github.com/LogicWizards/a2m8-f5/blob/techdebt/261229-Liberate-Libs-v0.4/.HANDOFF/SESSIONS/261229-ADM01-V04-Consolidation/README.md) (to-be: local branch not pushed) |

## Situation and assessment

The owner requested one home for all v0.4 F5 and DNS library functions instead of a split between ADO and the toolkit. A2M8-F5 local commit `eacd9d6851f85e85946e91d28c428a0a63d8db5f` consolidates them on `techdebt/261229-Liberate-Libs-v0.4`; automation keeps explicit-root compatibility loaders and its v0.3 CLI is unchanged.

The standalone builder now extracts the exact committed `Functions-F5API-Libs-v0.4.ps1` blob with SHA-256 `a672e90086f6fc260da0d20d0f5a3136cf0a5930e861cdb336ff96d1c1879ddf`. The CLI verifies that pin and loads the packaged API filename. The package now contains the complete API library, not the earlier object-only subset; additional legacy entry points are not certified for live use. The standalone package/plan suite passed 7/7; toolkit and automation compatibility suites passed 33/33 and 28/28 respectively.

No live F5, DNS or AD query, traffic, IIS change, sync, push or merge occurred. SwagWAF Apply and Restore stay disabled. Target interoperability, consumers, recovery, HA, the Windows snapshot issue, five live cases and full regression remain open. Rights, licensing and disclosure must be resolved before distribution; AutoDoc ingestion is unverified.

The original toolkit checkout was renamed to `a2m8-f5` after reboot; the former name is a compatibility junction and Git's linked worktree was repaired. An earlier partial move was reversed without overwrite and 114 restored files were individually hash-verified. Both worktrees remain accessible and the original checkout's pre-existing dirty status was preserved; reconcile its separate changes before integration.

## Next

Review the coordinated local branches; do not publish without separate approval. Continue standalone/dashboard integration and controlled fixture verification while preserving the explicit live-device and directory-query approval boundaries.
