# SwagWAF Trestle Board

```
# --------------------------------------------------------------------------
# NOTES:    TRESTLE-BOARD.md
# --------------------------------------------------------------------------
# ABSTRACT: Active work, ownership, and handoff status for SwagWAF.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - owner clarification
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - MAC-09 critical path
# UPDATED: 261223 BY: Joe Negron - LogicWizards - fixed-timer review handoff
# UPDATED: 261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - merge reconciliation
# UPDATED: 261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - ADM01 regression handoff
# UPDATED: 261228 BY: Joe Negron - LogicWizards - Windows regression return
# UPDATED: 261228 BY: Joe Negron - LogicWizards - owner-requested self-canary tests
# UPDATED: 261228 BY: Joe Negron - LogicWizards - overnight wrap boundary
# UPDATED: 261228 BY: Joe Negron - LogicWizards - dashboard sandbox
# UPDATED: 261228 BY: Joe Negron - LogicWizards - standalone deployment design wrap
# UPDATED: 261229 BY: Joe Negron - LogicWizards - standalone delivery offline checkpoint
# UPDATED: 261229 BY: Joe Negron - LogicWizards - coordination design wrap
# UPDATED: 261229 BY: Joe Negron - LogicWizards - shared toolkit core integration
# UPDATED: 261229 BY: Joe Negron - LogicWizards - consolidated v0.4 dependency
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Project instructions | [AGENTS.md](AGENTS.md) |
| Human guide to agent instructions | [AGENTS.md FAQ](AGENTS.md-FAQ.md) |
| Durable workflow and handoff | [.HANDOFF/PROTOCOL.md](.HANDOFF/PROTOCOL.md) |
| Current technical state and evidence | [.HANDOFF/STATE.md](.HANDOFF/STATE.md) |
| Architecture decisions | [.HANDOFF/DESIGN.md](.HANDOFF/DESIGN.md) |
| Current requirements | [.HANDOFF/SPEC-v0.4.x.md](.HANDOFF/SPEC-v0.4.x.md) |

## Authority and working agreement

The project owner is the final authority. Collaborate on design, diagnosis, and deliverables; agent consensus does not replace owner decisions. Use dated sessions under `.HANDOFF/SESSIONS/` named `YYMMDD-<STUB>-Title`, with a `README.md` and any necessary evidence documents.

| Role | Responsibility |
|---|---|
| MAC09 | Own implementation, version/session/state updates, tests, and delivery pushes |
| ADM01 | Independently QA delivery, identify design drift, update master handoffs, and give next-iteration feedback |
| GPT6 | Independently review candidate versions and update the cheatsheet infographic |
| Owner | Approve decisions, scope, and separately gated device, security, production, or deployment activity |

DISCOVER, DOCUMENT, DESIGN, and REVIEW sessions wrap and commit locally; do not push until owner review and approval. DIAGNOSE and DELIVER sessions wrap and push their scoped work. Subagents, supervised machine-learning work, and MVx experiments require explicit approval for their goal and scope.

## Active work

### Consolidated v0.4 dependency, 261229

**Current:** [consolidation handoff](.HANDOFF/SESSIONS/261229-ADM01-V04-Consolidation/README.md) and [verification](.HANDOFF/SESSIONS/261229-ADM01-V04-Consolidation/TESTING.md). The standalone bundle pins the complete A2M8-F5 API library at local commit `eacd9d6`; product package/plan tests passed 7/7. Toolkit and automation compatibility tests passed 33/33 and 28/28.

**Gates:** Apply/Restore remain disabled; source rights/disclosure, AutoDoc, consumer discovery, target interoperability, Windows snapshot and live acceptance remain open. The toolkit checkout rename succeeded after reboot, with a compatibility junction and repaired linked worktree; reconcile the original checkout's separate changes. No live access or push.

### Earlier: shared F5 core integration, 261229

**Historical:** [integration handoff](.HANDOFF/SESSIONS/261229-ADM01-Shared-Core-Integration/README.md) and [test evidence](.HANDOFF/SESSIONS/261229-ADM01-Shared-Core-Integration/TESTING.md). The earlier standalone bundle pinned local A2M8-F5 commit `08b1156`; this was superseded by the consolidated dependency above. Generic and product offline PSST suites passed 24/24 and 7/7 in that round.

**Gates:** Apply/Restore remain disabled. AutoDoc ingestion, rights and disclosure review, authoritative consumers, device compatibility, Windows snapshot and live acceptance remain open. No live access or push.

### Earlier: coordination design wrap, 261229

**Handoff:** [coordination design](.HANDOFF/SESSIONS/261229-ADM01-Coordination-Design/README.md). Its bounded offline integration continued in the newer session above. Dashboard sample JSON remains non-executable and is not the CLI's flat changes input.

**Gates:** Live Apply/Restore remain disabled; consumer discovery, target interoperability, Windows snapshot and release acceptance remain open. No device, credentials, traffic, push or merge in this design round.

### Earlier: standalone deployment offline checkpoint, 261229

**Historical:** [delivery handoff](.HANDOFF/SESSIONS/261229-ADM01-Standalone-Delivery/README.md), [testing](.HANDOFF/SESSIONS/261229-ADM01-Standalone-Delivery/TESTING.md) and [standalone CLI](deploy/README.md). Local generic F5 commits `b4d5ec9` and `5af7168` supplied the earlier v0.4 SSH adapter and conservative consumer guard; the pin was replaced in the newer session above. Product CLI builds a portable package and candidate-bound offline plan. Generic PSST 24/24, product PSST 7/7, focused canary PyST 13 passed/five skipped.

**Blocked for live use:** apply/restore are explicitly disabled until authoritative consumer discovery and target interoperability are verified. The guard blocks another VIP with any attached rule, potentially blocking the production cluster; no non-VIP consumer or target behavior is proven. Only per-VIP String settings are modeled; shared and pattern DG provisioning remains separate. No credentials/device/traffic/sync, dashboard relocation, push or merge. Earlier Windows snapshot failure and release gates remain open.

### Standalone deployment design wrap; feature delivery next, 261228

**Start here:** [delivery self-handoff](.HANDOFF/SESSIONS/261228-ADM01-Standalone-Deployment-Design/AutoExec.Bot.md), [design wrap](.HANDOFF/SESSIONS/261228-ADM01-Standalone-Deployment-Design/README.md) and [Decision-44](.HANDOFF/DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership). Design branch `design/261228-standalone-deployment-contract` starts from `4b4dcee`; next branch `feature/261228-standalone-canary-deployment` starts at the local design wrap commit. No integration merge prerequisite.

**Ownership:** standalone SwagWAF CLI/artifact mapping here; generic reusable deployment in F5-Libs v0.4 with a pinned minimal distribution; dashboard/backend in its approved toolkit/dashboard repo. First build/test the standalone SSH/SCP/TMSH contract, then separately approve live scope, reconcile/read back the canary, run observer-backed cases and verify recovery. Move dashboard-only assets in a separate repository round, not the QA/test branch history.

**Boundary:** no runtime implementation, credentials, device/IIS changes, relocation, push or merge in this design round. Original historical branch/owner artifacts and other worktrees preserved. Use `ADM01.QA`, the session designation and feature-only commits; stop and ask on any issue. Windows snapshot, full/device acceptance and release gates stay open.

### Dashboard local sandbox wrap, 261228

**Current:** [canonical source](dashboard/README.md), [session](.HANDOFF/SESSIONS/261228-ADM01-Dashboard-Sandbox/README.md) and [validation](.HANDOFF/SESSIONS/261228-ADM01-Dashboard-Sandbox/TESTING.md). Branch `design/261228-swagwaf-dashboard-sandbox` starts from `8d96489`; existing IIS-DEV SwagWAF files are a hash-verified deployed copy, not another source fork. Candidate-aligned global/VIP sample planning, local JSON export and clearly labeled terminal simulation pass local browser checks, including hover descriptions and mobile width. Actual saved download matches preview SHA-256; missing automation event reconciled under owner direction.

**Next:** owner visual review; keep source edits in this repository and publish with the narrow script. No device, Credential Manager, DNS, IIS configuration or production change. HTTP/authentication and live backend/readback/diff/recovery are separate unimplemented gates. Wrap locally with the assigned designation through `ADM01.QA`; no push or merge.

### Overnight QA/UAT wrap; next session separate, 261228

**Start here:** [self-handoff](.HANDOFF/SESSIONS/261228-ADM01-Overnight-Wrap/README.md) and [wrap verification](.HANDOFF/SESSIONS/261228-ADM01-Overnight-Wrap/TESTING.md). Owner directs a local commit of the scoped overnight changes on `bugfix/261228-canary-tests`, using the ADM01 designation and only `ADM01.QA`; no push or merge. Earlier uncommitted-status entries below are historical.

**Next session:** reconcile the absent build marker/cached attached source under owner direction, then clean-only preflight and the approved bounded cases. No further operational testing is part of the closed overnight session. Known Windows snapshot and release blockers remain recorded; stop and ask if any issue arises.

### Self-canary tests written; deployed-source gate identified, 261228

**Tests ready, live identity BLOCKED:** [five strengthened tests](tests/README.md) target our existing anonymous IIS root. Focused offline validation: **13 passed, zero failed, five live skips**, with all five cases also exercised in the simulated flow. One real TLS-verified canary GET returned 200 without a build marker; preflight stopped before payloads. The collector cache shows attached source lacking marker code although the per-VIP opt-in is already `1`.

**Next:** reconcile deployed source/readback with the frozen candidate, then clean-only preflight and bounded observer-backed cases. See the [handback](.HANDOFF/SESSIONS/261228-ADM01-Canary-Tests/README.md). Local branch is `bugfix/261228-canary-tests`, including preserved uncommitted prior QA docs. No deployment, fixture mutation, IIS/auth change, commit or push. Windows snapshot and other release gates remain separate.

### ADM01 Windows regression return, 261228

**FAIL, not accepted:** exact fetched `dev` commit `a57b50b` has the expected committed source SHA-256 and only handoff-document differences from MAC09's tested `486d184`. Full offline PyST: **103 discovered, 97 passed, one failed, five skipped, exit 1**; all 79 iRule stubs pass. The existing Windows snapshot mode assertion still fails (`0o666` versus `0o600`). A limited synthetic DACL probe is not effective-access acceptance.

**Next:** owner reviews the [criterion return](.HANDOFF/SESSIONS/261228-ADM01-Windows-Regression/README.md) and [test evidence](.HANDOFF/SESSIONS/261228-ADM01-Windows-Regression/TESTING.md); agree Windows snapshot policy and the five legacy endpoint cases, arrange independent candidate/visual review and separately authorize live scope. No source/test changes, device access, traffic, commit or push. Local documentation is on `review/261228-adm01-regression`.

### v0.4.1 merge reconciliation and ADM01 handoff

**Status:** The owner merged the reconciliation; published `dev` at `8ac95c52` matched the tracked tree of tested commit `486d184`. Candidate identity, local test evidence, review steps and the ADM01 return are in the [current AutoExec handoff](.HANDOFF/SESSIONS/261227-MAC09-ADM01-Handoff/AutoExec.Bot.md). Production-device authorization and release acceptance remain separate.

### AC-18 fixed-window timer review

**Status:** Review package `6b248f0` is pushed to `design/261218-age-gist-bridge`, which is up to date with origin. The source and Tcl-stub regression changes cover fixed violation/block expiry and actual remaining retry time; they are not independently verified or accepted for release. Tests were not run because the authorized `TEST` terminal remained unresponsive after reinitialization, and VS Code test discovery found no matching test items. No target compile, runtime, traffic, HA, or performance evidence exists for this candidate.

**Scope and exclusions:** Explicit unblock/reset scopes and IP-only cross-VIP semantics remain open. Exclude the unrelated `examples/redaction/README.md` hunk and all untracked QA helper/credential artifacts. See the [session handoff](.HANDOFF/SESSIONS/261223-ac18-fixed-timers/README.md) and [test record](.HANDOFF/SESSIONS/261223-ac18-fixed-timers/TESTING.md).

### v0.4.1 delivery and independent QA

**Status:** Not accepted for release or deployment. The independently tested candidate `85b1c35de6da2e074a5be7291435e215052292c2` passed verify-only compilation on the QA standby with controls. Full PyST regression was not green: 59 passed, one failed on the Windows snapshot-permission assertion, and five post-deploy cases were skipped. No deployment, runtime traffic test, SIEM verification, or release acceptance is implied.

**MAC-09 critical path:** Follow the [ADM01 expedited feedback](.HANDOFF/SESSIONS/261218-ADM01-MAC09-Critical-Path/FEEDBACK.md): reconcile the owner-reported healthy live apps with the exact deployed source hash; resolve the Windows snapshot ACL regression without weakening the security assertion; implement and verify the accepted timer/reset behavior; then run the full suite against the exact candidate. The existing [QA handoff](.HANDOFF/SESSIONS/261218-qa-handoff-processing/README.md) and [acceptance matrix](.HANDOFF/ACCEPTANCE-v0.4.x.md) remain authoritative. The Gist bridge is paused and is not v0.4.1 scope.

### Proposed age-encrypted Gist bridge design

**Status:** The owner clarified the target as 1:1 or one-to-many encrypted inter-host messages, initially simple status notices and references, shown in a scrollable toolkit-dashboard feed with a detail modal. The existing draft is incomplete. Clarify delivery guarantees, payload classification, dashboard decryption placement, and whether any explicit action is exposed before revising it. The design-motion session is [261218-ADM01-Age-Encrypted-Gist-Bridge-Design](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md).

**Boundary:** No prototype, key generation or distribution, GitHub API calls, Gist creation or modification, operational messages, automation, or deployment is authorized. A GitHub “secret” Gist is unlisted, not private. Encryption with age alone does not authenticate the sender or prevent replay.

**Decision requested:** Clarify whether the service may be best-effort store-and-forward or needs queue-like durability, ordering, acknowledgements, and retries; decide where dashboard decryption occurs and whether the modal is display-only or has a separately confirmed action. Revisit the [draft design specification](.HANDOFF/SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/DESIGN-SPEC-DRAFT.md) after those decisions.
