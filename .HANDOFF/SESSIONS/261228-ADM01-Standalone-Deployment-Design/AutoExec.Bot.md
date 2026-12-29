# AutoExec: standalone deployment delivery self-handoff

```
# --------------------------------------------------------------------------
# NOTES: AutoExec.Bot.md
# --------------------------------------------------------------------------
# ABSTRACT: Bounded next-session implementation order and operational gates.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Design-session scope and ownership | [README.md](README.md) |
| Durable contract | [Decision-44](../../DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Design validation | [TESTING.md](TESTING.md) |
| Current state | [STATE.md](../../STATE.md) |
| Exact candidate bootstrap | [MAC09 handoff](../261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |
| Latest strengthened live-case contract | [Tests README](../../../tests/README.md) |
| Known Windows full-run result | [Windows regression](../261228-ADM01-Windows-Regression/TESTING.md) |

## Start here, in order

1. Use only the owner's assigned named terminal, `ADM01.QA`, and designation `JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF`. If unavailable or any operation fails, stop and ask; do not switch terminals.
2. Read this file, the design README, Decision-44, current STATE and repository AGENTS/PROTOCOL. Verify the clean assigned worktree `D:\PROJECTS\wwwizards\SwagWAF-QA-261228` on `feature/261228-standalone-canary-deployment`. Its initial commit must equal the tip of `design/261228-standalone-deployment-contract`. Do not commit directly to main/dev/qa/uat. Do not merge the historical design branch or move other worktrees.
3. Inspect existing source before implementation: `D:\PROJECTS\automation\F5\pwsh\Functions-F5API-Libs-v0.4.ps1`, `Invoke-F5ObjectOffline.ps1`, `Test-F5ObjectOffline.ps1`, `tests\F5Object.Tests.ps1` and the deployed credential helpers. Read that repository's instructions/state and inspect its dirty state. Obtain an assigned isolated feature worktree there before making generic-library changes; never silently edit its existing working branch.
4. Expose the same discover/plan/apply/verify/restore contract to the CLI and future server-side adapter. SwagWAF owns artifact-specific mapping; the generic library owns execution. Deliver a pinned minimal dependency usable without a full toolkit or sibling checkout. Preserve public signatures/callers or update directly dependent callers/tests together. Do not copy a separately maintained engine.
5. Bind plans to the exact committed candidate: revision `0.4.1-rc.261224.1`, marker `X-SwagWAF-Build: v0.4.1-rc.261224.1`, source SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. Use Git blob bytes, not an arbitrary CRLF working copy. A changed source requires a newly identified/tested candidate.
6. Implement credential-aware SSH/SCP/TMSH with verified host identity, bounded execution, explicit errors and private evidence. Credential acquisition is opt-in and never part of importing the library or building a plan. No passwords in native arguments, disk artifacts or logs; no blanket host-key acceptance. Do not run remote shell code while implementing offline.
7. Offline tests must cover absent and existing rule/DG objects, sparse overrides, preservation of unrelated/shared records, multiple consumers, exact ordered attachments/no double enforcement, no-op/drift, unsupported state, failed/ambiguous writes with no retry, readback mismatch and verified partial recovery. Preserve scoped source identity and original absence; do not turn a missing snapshot into an empty-state fallback.
8. Run the generic library's focused PSST cases and its CLI smoke, then directly affected SwagWAF tests using the existing registered PyST. PowerShell tests use PSST; no new runner/dependency installation without a demonstrated need. Do not weaken the Windows snapshot assertion or silently change legacy ezVIP behavior. Escalate regression when shared helpers/callers change.
9. Only after offline readiness obtain the complete authorized live management/credential scope and separate canary change/traffic checklist. The owner's provided canary target/access details remain restricted operational context, not a standing write grant. Confirm live source/DG presence and consumers, HA/control health, exact VIP and source, change window, approved diff, protected recovery data, observers, fixtures, rollback owner and cleanup.
10. Under that scope, deploy/read back the exact candidate and required records without shared-default surprises, automatic config-sync or broad runtime resets. Clean-only marker/content preflight comes first. Then run the five bounded tests only when POST behavior, approved tiered fixtures and actual backend/SIEM evidence are ready. The earlier missing marker is not resolved by a test rewrite or another opt-in toggle.
11. Record full offline regression and device evidence separately. Existing 97-pass/one-fail/five-skip full Windows run and 13-pass/five-skip focused changed-test run are historical baselines, not new acceptance. Five live tests do not cover the complete release matrix. Restore/read back approved changes and report residual runtime state.
12. Dashboard relocation is a separate repository round: confirm destination and assigned branch, transfer only `dashboard/` and relevant session evidence, verify deployment references and remove the old canonical source only after destination verification. Keep SwagWAF QA/test history here. The backend later invokes the proven library, never browser-side credential/SSH logic.
13. Wrap the implementation session with its own README/TESTING and current state/board updates; record exact candidate, dependency, tests, unresolved gates and recovery evidence. Commit locally with designation/co-author in the assigned feature branch. Push, merge and appliance changes remain separately approved.

## Expected handback

Return the standalone entry point and dependency/distribution contract; generic-library and SwagWAF commits; exact plan/result shapes; focused/full test results; PASS/FAIL/BLOCKED live criteria; preserved objects/absence and recovery outcome; remaining GUI relocation/backend and release gates. No simulated transport result is appliance acceptance.
