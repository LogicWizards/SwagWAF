# State: SwagWAF

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/STATE.md
# --------------------------------------------------------------------------
# ABSTRACT: Live v0.4.1 delivery status and historical v0.3.8 evidence.
# CREATED:  260518 BY: JN
# UPDATED:  260804 BY: Sol(GPT5.6)::Copilot:MAC-00
# UPDATED:  261213 BY: Copilot-SDK.VSCode::SwagWAF - local v0.4 design checkpoint
# UPDATED:  261213 BY: Copilot-SDK.VSCode::SwagWAF - publication IPv4 masking
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261217 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - governance session and worktree provenance
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - MAC-09 critical-path handoff
# UPDATED:  261218 BY: Joe Negron - LogicWizards - iRule timer correction
# UPDATED:  261219 BY: Joe Negron - LogicWizards - checkpoint preparation
# UPDATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards - Windows review
# UPDATED:  261221 BY: Joe Negron - LogicWizards - anonymous canary handback
# UPDATED:  261222 BY: Joe Negron - LogicWizards - anonymous-canary continuation
# UPDATED:  261221 BY: Joe Negron - LogicWizards - ADM01 Windows receipt
# UPDATED:  261222 BY: Joe Negron - LogicWizards - bounded deployment plan and handback terms
# UPDATED:  261222 BY: Joe Negron - LogicWizards - parallel delivery packet
# UPDATED: 261223 BY: Joe Negron - LogicWizards - timer review branch wrap
# UPDATED: 261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - reconcile candidate
# UPDATED: 261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - current ADM01 handoff
# UPDATED: 261228 BY: Joe Negron - LogicWizards - independent Windows regression
# UPDATED: 261228 BY: Joe Negron - LogicWizards - bounded self-canary tests and preflight
# UPDATED: 261228 BY: Joe Negron - LogicWizards - overnight wrap and self-handoff
# UPDATED: 261228 BY: Joe Negron - LogicWizards - dashboard sandbox
# UPDATED: 261228 BY: Joe Negron - LogicWizards - standalone deployment design wrap
# UPDATED: 261229 BY: Joe Negron - LogicWizards - standalone delivery offline checkpoint
# UPDATED: 261229 BY: Joe Negron - LogicWizards - coordination design wrap
# UPDATED: 261229 BY: Joe Negron - LogicWizards - shared toolkit core integration
# UPDATED: 261229 BY: Joe Negron - LogicWizards - consolidated v0.4 dependency
# UPDATED: 261230 BY: Joe Negron - LogicWizards - deployment-script QA handoff
# UPDATED: 261230 BY: Joe Negron - LogicWizards - Windows snapshot ACL fix
# UPDATED: 261231 BY: Joe Negron - LogicWizards - rc.261231.1 per-request DG fix live
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# STAGE:    POST-RELEASE-DEVELOPMENT
# --------------------------------------------------------------------------
```

## Relations

| Relation | Target |
|---|---|
| Current Windows snapshot fix and offline regression | [Fix handoff and limitations](SESSIONS/261230-ADM01-Windows-Snapshot-Fix/README.md) |
| Latest deployment-script QA and delivery return | [Offline results and AutoExec](SESSIONS/261230-ADM01-Deploy-Script-QA/README.md) |
| Current dependency pin | [Consolidated v0.4 integration](SESSIONS/261229-ADM01-V04-Consolidation/README.md) |
| Latest offline integration | [Shared core integration and test evidence](SESSIONS/261229-ADM01-Shared-Core-Integration/README.md) |
| Latest design and next delivery | [Coordination design and tool-integration handoff](SESSIONS/261229-ADM01-Coordination-Design/README.md) |
| Current standalone delivery | [Offline checkpoint, disabled live mutation and next steps](SESSIONS/261229-ADM01-Standalone-Delivery/README.md) |
| Next delivery self-handoff | [Standalone deployment AutoExec](SESSIONS/261228-ADM01-Standalone-Deployment-Design/AutoExec.Bot.md) |
| Approved deployment ownership | [Decision-44](DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Current dashboard sandbox | [Local planning UI and download-verification blocker](SESSIONS/261228-ADM01-Dashboard-Sandbox/README.md) |
| Current ADM01 bootstrap | [Candidate identity, test order and return](SESSIONS/261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |
| Current ADM01 Windows return | [97 passes, snapshot failure, five skips and remaining gates](SESSIONS/261228-ADM01-Windows-Regression/README.md) |
| Current self-canary tests | [Strengthened five cases and actual missing-marker preflight](SESSIONS/261228-ADM01-Canary-Tests/README.md) |
| Start next session | [Closed overnight QA/UAT wrap and self-handoff](SESSIONS/261228-ADM01-Overnight-Wrap/README.md) |
| ADM01 candidate receipt | [Windows run, ACL evidence and device blockers](SESSIONS/261221-ADM01-Canary-Receive/README.md) |
| Parallel MAC09 delivery | [Exact checkpoint, offline deliverables and decision boundaries](SESSIONS/261222-ADM01-Parallel-Delivery/README.md) |
| Current requirements | [v0.4.x specification](SPEC-v0.4.x.md) |
| Evidence and remaining gates | [Acceptance-to-evidence matrix](ACCEPTANCE-v0.4.x.md) |
| Operator questions and comparisons | [FAQ](../FAQ.md) |
| Design decisions | [Design](DESIGN.md) |
| Active delivery evidence | [261216 delivery continuation](SESSIONS/261216-v041-delivery-continuation/README.md) |
| Earlier implementation handback | [261215 settings and identity handback](SESSIONS/261215-settings-identity-handback/README.md) |
| Independent review handback | [261215 independent review](SESSIONS/261215-independent-review-handback/README.md) |
| QA cases and AS-BUILT checklist | [Device testing and handback](../docs/testing-v04-device.md) |
| Continuity protocol | [SwagWAF handoff protocol](PROTOCOL.md) |
| Active project queue | [SwagWAF Trestleboard](../TRESTLEBOARD.md) |
| Current ADM01 design motion | [Age-encrypted Gist bridge proposal](SESSIONS/261218-ADM01-Age-Encrypted-Gist-Bridge-Design/README.md) |
| MAC-09 expedited delivery feedback | [Critical-path handoff](SESSIONS/261218-ADM01-MAC09-Critical-Path/FEEDBACK.md) |
| Delivery agent toolchain | [Shared terminal, test runner and publication checks](PROTOCOL.md#delivery-agent-toolchain) |
| Fixed-window timer review wrap | [Owner-authorized review handoff](SESSIONS/261223-ac18-fixed-timers/README.md) |
| Wrap test evidence | [Offline results and mock boundaries](SESSIONS/261216-v041-delivery-continuation/TESTING.md) |
| Early QA snapshot | [Preflight and tester return template](SESSIONS/261217-v041-qa-preflight/README.md) |
| Latest independent QA handoff | [Device compile, regression and owner decisions](SESSIONS/261216-acceptance-discovery-gap-analysis/README.md#delivery-handoff-261218) |
| QA processing handback | [Reconciliation, blockers and next actions](SESSIONS/261218-qa-handoff-processing/README.md) |
| iRule timer correction | [Local implementation and test evidence](SESSIONS/261218-MAC09-iRule-Timers/README.md) |
| Anonymous-canary continuation | [Provisional checklist, marker and blockers](SESSIONS/261222-MAC09-Canary/README.md) |
| Latest ADM01 review | [Windows regression and delivery feedback](SESSIONS/261219-ADM01-v041-Review/README.md) |
| ADM01 regression recheck | [Fresh pull and repeated Windows regression](SESSIONS/261219-ADM01-Regression-Recheck/README.md) |
| Accelerated MAC-09 handback | [Frozen candidate and QA critical path](SESSIONS/261219-ADM01-Accelerated-Handback/README.md) |
| Anonymous canary closeout | [Verified baseline, build marker and finite delivery](SESSIONS/261221-ADM01-Anonymous-Canary-Handback/README.md) |
| Historical reconciliation | [Prior merge reconciliation and device cases](SESSIONS/261224-MAC09-Merge-Reconciliation/AutoExec.Bot.md) |
| Earlier discovery candidate | [Bounded discovery, prior evidence and tester return](SESSIONS/261222-MAC09-Bounded-Discovery/README.md) |
| Previous candidate packet | [Revision, reproduction and proposed contracts](SESSIONS/261222-MAC09-Candidate/README.md) |
| ADM01 parallel delivery | [Received packet at `6543f85`](https://github.com/LogicWizards/SwagWAF/blob/6543f85e1ddca67184e15065c18d1603c90d61ab/.HANDOFF/SESSIONS/261222-ADM01-Parallel-Delivery/README.md) |
| MAC-09 critical-path priorities | [Pushed feedback at `00a8acd`](https://github.com/LogicWizards/SwagWAF/blob/00a8acd/.HANDOFF/SESSIONS/261218-ADM01-MAC09-Critical-Path/FEEDBACK.md) |
| Relations-table example | [AI-Labs: session logs as training data](https://github.com/wwwizards/ai-labs/blob/main/observations/patterns/260527-pickaxe-session-logs-as-training-data.md) (remote path inferred; availability not verified) |

## Current checkpoint: canary live on `0.4.1-rc.261231.1`, all five live cases pass, 261231

**AS-BUILT 2027-01-01T02:51Z, from `ADM01.QA`.** The tiered pattern DG `/Common/dg_swagwaf_jailbreak_patterns` (68 records) was created and synced. MEDIUM still returned the backend 405 on `0.4.1-rc.261230.1`. Root cause: `RULE_INIT` set `dg_jailbreak_ready` once. The DG arrived after the rule loaded, and REST re-saves of the rule never re-ran `RULE_INIT` (no init log line appeared in any `/var/log` file), so the gate stayed closed. Fix `0.4.1-rc.261231.1`: `HTTP_REQUEST_DATA` resolves the fully qualified DG on every request, using the guard pattern the proxy DG already uses, so `RULE_INIT` is informational only. This reverses the 260518 D-02 "check once" choice on live evidence. A new regression test failed on the old rule and passes on the fix. The LF-normalized SHA-256 is `6fd53a692c6c3cf4b025639597de9fa5b44d5fa92427accfb4a98e127f3e7df7`. The REST cutover staged `iRule-SwagWAF_rc261231_1`, and its readback hash matched. It swapped only the canary attachment, and the smoke GET passed. The cluster was config-synced `In Sync` at 02:51:46Z. No save command was issued.

Live suite, 02:55:31–02:57:40Z: clean, client-XFF (backend W3C row), LOW (SIEM `LOW_RISK` line, not blocked), MEDIUM 400 and HIGH 403 all **PASS**. Evidence came from the canary backend, IIS site `default` on this host. To record the client-XFF headers the iRule inserts, the owner-approved run added the IIS custom log fields `X-Forward-For` and `X-Custom-XFF`. Rollback: `appcmd set site default "/-logFile.customFields.[logFieldName='X-Forward-For']"`, and the same for `X-Custom-XFF`. IIS flushes its log about 10 s after a request, so the evidence run waits 20 s per request. [Testing evidence](SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary).

Rollback: reattach `/Common/iRule-SwagWAF_rc261230_1`, which still exists unattached, then delete `iRule-SwagWAF_rc261231_1`. Delete the old rule after a soak period. The CLI, dashboard and post-deploy defaults pin `rc.261231.1`. The PSST plan cases read the iRule blob committed at HEAD, so they pass only after the owner commits the source.

## Previous checkpoint: canary live on `0.4.1-rc.261230.1`, 261230

**AS-BUILT 2026-12-30T12:28Z, from `ADM01.QA`.** The cluster owner completed the HA sync. Certificate-validated iControl REST over HTTPS, with the approved vault password credential and no SSH keys, confirmed the node was `ACTIVE`, the cluster `In Sync`, and the attachment unchanged from the protected before-state. The run then staged the reviewed draft as a new rule, `iRule-SwagWAF_rc261230_1`. Its readback matched `a1f4c38c…`, the LF-normalized source hash. Only the canary VIP's single attachment was swapped, and readback showed only the new rule. The settings group, the old rule, other VIPs, save and config-sync were untouched. The run left the cluster `ACTIVE` with `Changes Pending`. At the owner's direction, it was config-synced to the single failover group at 12:35Z. Afterward the cluster was `In Sync`, and the canary had only the new rule attached.

Live behavior: the clean GET returned 200 with exactly one `X-SwagWAF-Build: v0.4.1-rc.261230.1` header and the expected body. A HIGH injection POST was rejected at the F5 with HTTP 400 JSON `invalid_request` and no backend marker. That is the documented static-fallback first-hit response, because the tiered pattern data group is absent. XFF, LOW and MEDIUM were skipped because their backend W3C, SIEM or tiered-DG prerequisites were missing. The post-deploy client previously hard-coded 403 for HIGH. It now follows the documented 400-fallback/403-DG contract, and the offline client suite passed 14/14. [Testing evidence](SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary).

Rollback: reattach the original rule recorded in the protected before-state, then delete `iRule-SwagWAF_rc261230_1`. The cutover script does this automatically on any failure. The source, test fix and session scripts are uncommitted for owner review. The product CLI still pins the old candidate, and Apply/Restore remain disabled. The committed pin and productizing the HTTPS writer into the CLI are follow-ups.

The [standalone bundle](../deploy/README.md) still uses A2M8-F5 `a762472`. Toolkit PSST passed 42/42 and the repinned bundle passed 8/8 offline with the old candidate.

## Earlier checkpoint: Windows snapshot ACL fix, 261230

Uncommitted on `dev` (base `035e5f1`, same as `UAT`) in the single `SwagWAF` checkout, the updater enforces a protected Windows snapshot ACL and refuses broad existing directories before mutation. The full offline Windows suite passed 114, failed 0 and skipped five live cases; 22 focused data-group tests passed. See the [fix handoff](SESSIONS/261230-ADM01-Windows-Snapshot-Fix/README.md) and [test record](SESSIONS/261230-ADM01-Windows-Snapshot-Fix/TESTING.md). Effective access and trusted-parent race limitations remain; no live deployment was performed. [Consolidation PR #4](https://github.com/LogicWizards/SwagWAF/pull/4) is merged into `dev` and `UAT` (`035e5f1`); this fix is uncommitted on `dev` for owner review.

## Earlier checkpoint: deployment-script QA, 261230

On `qa/261230-canary-source-reconciliation` at tested base `6f40351`, the shared F5 offline suite passed 33/33 and the SwagWAF bundle/plan suite passed 7/7. [QA handoff](SESSIONS/261230-ADM01-Deploy-Script-QA/README.md), [results](SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md) and [delivery AutoExec](SESSIONS/261230-ADM01-Deploy-Script-QA/AutoExec.Bot.md). Live Apply/Restore remain disabled; no device deployment, traffic or acceptance occurred. The owner wants actual deployment-script and synthetic-canary behavior assessed, followed by an evidence-based AS-BUILT, GPT6 review and README/cheatsheet updates, then return to QA.

## Earlier checkpoint: shared F5 core integration, 261229

The standalone package now pins the locally committed A2M8-F5 object core `08b11567ffdef3c12cfc80f6bb447bda72038656`; the generic suite passed 24/24 and the product package/plan suite passed 7/7. See the [integration handoff](SESSIONS/261229-ADM01-Shared-Core-Integration/README.md) and [test evidence](SESSIONS/261229-ADM01-Shared-Core-Integration/TESTING.md). This is an offline dependency change, not a dashboard relocation or device acceptance. Apply and Restore remain disabled. AutoDoc consumption, source rights, publication, consumer coverage, device interoperability and the previously recorded Windows/full acceptance gates remain open.

## Earlier checkpoint: coordination design wrap and tool integration, 261229

The owner selected a local design wrap and a separate SwagWAF tool-integration delivery round. [Coordination handoff](SESSIONS/261229-ADM01-Coordination-Design/README.md) records the board/state relationship, renewal cadence, completion preservation and the next offline integration slice. The existing dashboard JSON is simulation-only and is not the CLI's flat changes input; no automatic conversion or live execution is implied. Existing deployment ownership and all device gates remain in force.

## Earlier checkpoint: standalone delivery offline, 261229

The standalone product CLI/package and generic F5 SSH adapter are implemented to an offline checkpoint, not a live deployment. F5 branch `feature/261229-ssh-object-deployment` at local `5af7168` is pinned by Git blob and is not pushed; the product branch is `feature/261228-standalone-canary-deployment`. Generic PSST **24/24**, package/plan PSST **7/7**, focused canary PyST **13 passed/five live skips**. Apply/restore are explicitly disabled pending authoritative consumer coverage and target interoperability. See [delivery handoff](SESSIONS/261229-ADM01-Standalone-Delivery/README.md) and [testing](SESSIONS/261229-ADM01-Standalone-Delivery/TESTING.md).

The conservative guard blocks other VIPs with any attached rule, so it may prevent a canary on a multi-VIP cluster; it does not prove all group consumers. No credentials, device calls, traffic, sync, IIS changes or dashboard relocation occurred. Existing Windows snapshot failure and full device/release gates remain open. No merge or push; do not claim readiness for live deployment.

## Earlier checkpoint: standalone deployment design wrapped, 261228

The owner approved a standalone SwagWAF CLI backed by the generic F5 v0.4 library, with toolkit/dashboard UI and server-side integration in their own repository. [Decision-44](DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) records ownership, pinned minimal distribution, SSH/SCP/TMSH-first sequencing, preservation/consumer-aware recovery and deferred dashboard relocation. The [design wrap](SESSIONS/261228-ADM01-Standalone-Deployment-Design/README.md) starts from sandbox `4b4dcee` on `design/261228-standalone-deployment-contract`; the next clean branch is `feature/261228-standalone-canary-deployment` at the design wrap commit. Start with [AutoExec](SESSIONS/261228-ADM01-Standalone-Deployment-Design/AutoExec.Bot.md). No merge into dev is required to begin.

Local implementation preparation is approved; live credentials/discovery, appliance changes/traffic, publication and release remain separate gates. The owner reports one canary VIP/one iRule; authoritative state is not checked. Shared-DG/multiple-consumer behavior in other clusters requires stricter scoped plans. The standalone CLI is not implemented, GUI is not live-capable, Windows snapshot failure and observer-backed/device acceptance remain open. No source/test/dashboard changes or cross-repository relocation occurred in this design session.

## Earlier checkpoint: dashboard sandbox continuation, 261228

Owner selected local dashboard work with no device access. New branch `design/261228-swagwaf-dashboard-sandbox` starts from QA wrap `8d96489`. Canonical source now lives in `dashboard/`, with a narrow hash-verifying publisher for the existing IIS-DEV copy. Actual candidate names/keys, local JSON planning, numeric validation and terminal simulation are implemented. Browser interaction, hover, 390-pixel layout and asset/script/network checks passed. The download-event timeout was reconciled under owner direction: the actual saved JSON exactly matched the preview hash, with no repeated download or application fix. See the [local wrap](SESSIONS/261228-ADM01-Dashboard-Sandbox/README.md). No credentials or devices were accessed. Owner visual review and IIS HTTP/authentication remain separate; live backend and deployment are not wired.

## Earlier checkpoint: overnight QA/UAT wrapped, 261228

The owner requested that overnight QA stop at this boundary, wrap and commit locally on the assigned branch. [Start the next session with the self-handoff](SESSIONS/261228-ADM01-Overnight-Wrap/README.md). Local commit scope is the overnight QA/test/status/evidence work on `bugfix/261228-canary-tests`, with the ADM01 designation and exclusive `ADM01.QA` terminal; no push, merge or deployment. Earlier uncommitted-status statements remain historical.

The new session's first operational question is the absent canary build marker and cached attached source without marker code despite the opt-in record being `1`. Obtain owner direction for source reconciliation; do not continue deployment in the closed overnight session or treat its baseline as live acceptance. Runtime results remain 97/1/5 for the original full run and 13/0/5 for the focused changed-test run. Stop and ask on any issue.

## Earlier phase: self-canary test strengthening, 261228

- **Owner direction:** write the tests using our existing IIS-backed canary. The five live cases now default to anonymous `/`, validate exact response/build/error content, and require correlated backend aliases and LOW-risk SIEM evidence rather than treating 404/500 or unobserved logs as a pass. LOW/MEDIUM require the approved tiered DG.
- **Focused offline validation:** 18 discovered, **13 passed, zero failed, five live skips**, exit 0. A simulated complete-flow test exercises all five cases, including explicit IIS POST-405 behavior. It is not appliance evidence; the original full-run record below remains unchanged.
- **Actual canary preflight:** one TLS-verified GET at 08:38:10 UTC returned 200 without the expected build header. Preflight stopped before test methods, XFF or payloads. Existing local collector cache shows attached source without marker code despite per-VIP `canary_build_header=1`; reconcile exact deployed source, not another toggle of that record. Cache is not live readback.
- **Next:** source/readback reconciliation through the approved operator lane, then clean-only preflight and the bounded five cases with approved observer exports and tiered fixtures. See the [complete invocation/checklist](../tests/README.md) and [test evidence](SESSIONS/261228-ADM01-Canary-Tests/TESTING.md). No source, appliance, IIS or directory configuration was changed.
- **Local work:** `bugfix/261228-canary-tests`; the preceding uncommitted Windows QA documentation was carried forward intact. No commit/push/merge. Do not equate the changed test package with the clean exact-candidate full-run checkout.

## Earlier phase: ADM01 Windows regression return, 261228

- **Exact candidate received:** fetched `dev` at `a57b50b61f6688ea22a5c69f296c641a0f3b7228`; only five reviewed handoff documents differ from MAC09's tested `486d1840a05b8181dfcf0731081c177bc23be937`. Committed source SHA-256 is `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`; the Windows checkout matches after CRLF-to-LF normalization.
- **Independent Windows result:** 103 discovered, **97 passed, one failed, five skipped, exit 1**. All 79 iRule Tcl-stub cases passed. Snapshot mode still reports `0o666` instead of asserted `0o600`; no source/test change or weaker assertion was made. MAC09's macOS result is not a Windows pass.
- **ACL limit:** the synthetic temporary snapshot probe observed no broad-user rules on the inspected objects; it does not establish complete effective access or arbitrary-destination privacy. The Windows snapshot gate remains open.
- **Next:** review the [per-criterion return](SESSIONS/261228-ADM01-Windows-Regression/README.md), agree the Windows snapshot policy/fix and legacy endpoint applicability, obtain independent candidate and visual review, then separately authorize the complete production-canary checklist. No live query, traffic, compile, mutation, HA, SIEM or rollback evidence was obtained here.
- **Local-only review:** work is isolated on `review/261228-adm01-regression`; pre-existing checkout changes are preserved. No commit, push, merge or PR was performed in this review.

## Earlier phase: ADM01 regression handoff, 261227

- **Published candidate:** `dev` was verified at `8ac95c52fe0f9100ea2b0b94b7305a5b8b282d33`, with the same tracked tree as locally tested `486d1840a05b8181dfcf0731081c177bc23be937`. A later handoff-only commit must be distinguished from this tested commit.
- **Local evidence:** the post-commit run at `486d184` reported 98 passed and five skips; the committed iRule SHA-256 is `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. See the [current ADM01 bootstrap](SESSIONS/261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) and [test record](SESSIONS/261227-MAC09-ADM01-Handoff/TESTING.md).
- **Open gates:** independent review, Windows regression and ACL, authorized BIG-IP compile/runtime and HA, SIEM, rollback, scoped reset/control, notifications, AS-BUILT and owner-approved visual. `WARN_ONLY` remains selected; active device work needs separate authorization. Five legacy post-deploy skips require applicability assessment and are not the complete device plan.

## Earlier phase: merge reconciliation, 261224

- **Historical branch state:** `bugfix/v041-merged-conflict-reconciliation`, based on merge `81611e56ccf074b49cb80230c5bdbc9b4fbec564`; the reconciliation was subsequently committed and merged.
- **Historical candidate:** working source revision and opt-in marker `0.4.1-rc.261224.1`; its prior working-tree state is recorded in the [historical handoff](SESSIONS/261224-MAC09-Merge-Reconciliation/AutoExec.Bot.md). Its unpublished-candidate statements are superseded by the current phase above.
- **Open gates:** independent review of final commit, Windows regression and snapshot ACL, authorized BIG-IP compile/runtime and HA, SIEM, rollback, scoped reset/control, notifications, AS-BUILT and owner-approved visual. `WARN_ONLY` remains the selected production-canary preference; active device work requires separate scope approval.
- **Review:** the structured lists and near-top relations aid scanning, but the committed merge included conflict markers, duplicate and stale entries, and a source differing from the earlier locally tested candidate. This update preserves the historical material while removing the conflict markers.

## Earlier phase: owner-authorized fixed-timer review, 261223

The owner requested that the existing fixed-window timer changes be wrapped and pushed for review on `design/261218-age-gist-bridge`; the scoped package was published as commit `6b248f0` and the origin branch was confirmed up to date. This authorizes review, not merge, release, deployment, or device testing. The implementation and focused Tcl-stub regressions are documented in the [session handoff](SESSIONS/261223-ac18-fixed-timers/README.md). Tests were not run: the authorized `TEST` terminal remained unresponsive after reinitialization, and VS Code test discovery found no matching test items. No BIG-IP compile, runtime, traffic, HA, or performance verification is claimed.

The scope is limited to fixed violation/block expiry and accurate remaining retry time. Explicit unblock/reset scopes and the IP-only cross-VIP contract remain open. The unrelated `examples/redaction/README.md` hunk and untracked QA helper/credential artifacts are excluded from publication.

## Previous phase: independent QA feedback, 261218
## Earlier phase: parallel candidate continuation, 261222

Fetched and read ADM01's `6543f85` packet and independent receipt. The new local source checkpoint is `d779583b1a1e659fcbfe38b450842675555908ae`, revision `0.4.1-rc.261222.1`, marker `v0.4.1-rc.261222.1` and LF SHA-256 `cf81a7de0f73be1bbe194efa9ed2ccd5a96129f8610b6680ba86c1d5aed9511a`. The post-commit macOS suite reports 80 passed and five skipped; the prior Windows candidate had one snapshot assertion failure. The [candidate packet](SESSIONS/261222-MAC09-Candidate/README.md) reproduces the old-block discovery gap and recommends bounded discovery, reset/control and notification contracts without claiming implementation or approvals. ADM01 owns deployment-helper and Windows snapshot work. The candidate commit is local until publication or transfer is verified.

## Earlier phase: anonymous-canary continuation, 261222

ADM01's [published handback](https://github.com/LogicWizards/SwagWAF/blob/488684f/.HANDOFF/SESSIONS/261221-ADM01-Anonymous-Canary-Handback/README.md) reports an anonymous IIS-backed VIP returning HTTP 200 on a production cluster, but the prior source was an experimental copy, not this candidate. Login troubleshooting is separate. The per-VIP-only marker and cache-freshness correction are in QA source checkpoint `d47507b5ebfa13063d3b6b356f731560a2c8d762`; the [post-commit local regression](SESSIONS/261222-MAC09-Canary/TESTING.md) reports 79 passes and five device-dependent skips. The narrow independent marker follow-up found no significant issues; final-release commit review remains open.

## Earlier phase: anonymous canary closeout, 261221
- Protected-application login still fails with the iRule detached, but the existing anonymous root returns HTTP 200 through the test VIP. A subsequent benign probe and collector snapshot show a working baseline with a SwagWAF attachment again. Authentication troubleshooting is no longer a prerequisite for HTTP-level iRule checks. The [new delivery handback](SESSIONS/261221-ADM01-Anonymous-Canary-Handback/README.md) requests one frozen candidate, a non-secret canary build marker and a finite tester package; it does not claim release acceptance or authorize active tests. The test VIP is on a production cluster. Final source identity, scoped test approval and remaining acceptance gates still apply.
## Earlier phase: ADM01 Windows receipt, 261221
- **261222 parallel continuation:** owner requested ADM01's isolated helper/offline tests and asked what MAC09 can deliver meanwhile. The [self-contained packet](SESSIONS/261222-ADM01-Parallel-Delivery/README.md) assigns new candidate identity, bounded pre-existing-block reproduction/fix or proposal, precise control/notification contracts and acceptance reconciliation. It does not duplicate toolkit transport or grant live scope. This review branch carries the packet and independent receipt/evidence; MAC09 receipt and execution remain unconfirmed. Frozen policy source/tests remain unchanged.
- **261222 owner planning direction:** keep policy readiness separate from the bounded deployment-tool enabler. Exact iRule source upload, preserved ordered attachments and the minimum safe plan/apply/readback/restore path belong in a separate v0.4 helper, with per-VIP record preservation. Full toolkit refactor, repository extraction, dashboard/VSIX/MCP and AAP/AS3 are not prerequisites. Existing SwagWAF acceptance items still require evidence or explicit owner disposition. See the [toolkit planning handoff](https://github.com/LogicWizards/a2m8-f5/blob/main/.HANDOFF/SESSIONS/261222-swagwaf-deployment-mvp.md) (to-be; local draft, not published).
- **Owner protocol clarification:** wrap synchronizes local session/related 5-star/trestleboard records; a completed handback additionally includes a reviewed local commit, not necessarily publication. Explicitly name Git publication versus F5 deployment; save/sync and live test scope remain separate approvals. No implementation or live operation took place in this planning checkpoint.
- Fetched delivery `00ddf0c`; source/tests match requested checkpoint `d47507b5ebfa13063d3b6b356f731560a2c8d762` and its stated LF SHA-256. Independent Windows suite: **78 passed, one failed, five skipped**, all 60 iRule stub tests passing. The snapshot POSIX-mode failure remains; a synthetic Temp-based DACL probe found no broad-principal ACEs but does not establish effective access or private permissions at every configurable destination. Final delivery documentation redaction checks passed with zero replacements.
- Current collected attached source lacks the candidate marker and setting; anonymous HTTP 200 is not candidate acceptance. Compile/deployment/readback, marker opt-in and coordinated active tests remain BLOCKED. See the [ADM01 findings and consolidated operator actions](SESSIONS/261221-ADM01-Canary-Receive/README.md). No runtime source, device, IIS or directory configuration changed.

## Earlier phase: anonymous-canary continuation, 261222
- ADM01's [published handback](https://github.com/LogicWizards/SwagWAF/blob/488684f/.HANDOFF/SESSIONS/261221-ADM01-Anonymous-Canary-Handback/README.md) reports an anonymous IIS-backed VIP returning HTTP 200 on a production cluster, but the prior source was an experimental copy, not this candidate. Login troubleshooting is separate. The per-VIP-only marker and cache-freshness correction are in QA source checkpoint `d47507b5ebfa13063d3b6b356f731560a2c8d762`; the [post-commit local regression](SESSIONS/261222-MAC09-Canary/TESTING.md) reports 79 passes and five device-dependent skips. The narrow independent marker follow-up found no significant issues; final-release commit review remains open.
- The [production-canary release candidate and tester package](SESSIONS/261222-MAC09-Canary/README.md) gives the checkpoint commit, source hash, fixture, bounded checks, rollback and requested return. The owner directed production-canary testing now; operators must coordinate the exact target and test scope. Scoped reset/control, notifications, the data-group pre-write guard, pre-existing-block discovery and other acceptance gates remain open. No target compile, deployment, runtime test, HA/rollback exercise, SIEM receipt or visual approval is claimed.

## Earlier phase: MAC-09 development checkpoint preparation, 261219
- This checkpoint was prepared on `feature/v0.4-policy-control`, based at `6862500`; verify current commit and publication status using Git. The previous source at `85b1c35de6da2e074a5be7291435e215052292c2` (blob SHA-256 `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`) passed verify-only compilation, but that result does not cover the timer or cross-VIP preference changes. The candidate supports WARN_ONLY, LOCAL_ONLY and GLOBAL through shared settings and per-VIP overrides; GLOBAL honors destination exceptions. The full local PyST suite passes 76 tests with five post-deploy tests skipped and zero failures, including 57 iRule Tcl-stub tests. No target compile or runtime test of the changed source has been performed.
- **Historical working-tree provenance:** At that checkpoint, exploratory assistant edits to the iRule and tests were not an independently tested candidate or accepted delivery. The subsequent owner authorization and timer review are recorded above; do not confuse that historical state with the current reconciliation.

## Earlier phase: ADM01 independent checkpoint review, 261219
- The owner confirmed `WARN_ONLY` was already selected. The [accelerated handback](SESSIONS/261219-ADM01-Accelerated-Handback/README.md) prioritizes an exact candidate, explicit disposition of the warning discovery gap, and separately authorized isolated QA validation. It does not approve any scope deferral or production change.
- **Next for MAC-09:** reconcile the owner's report that public-facing apps are healthy with the exact active source hash; the available QA record is a verify-only compile and does not identify a deployed candidate. Resolve the Windows snapshot ACL regression without weakening its security assertion, complete accepted timer/reset behavior, then run the full suite on the exact candidate. ADM01 cannot give a completion thumbs-up from the existing results: regression has one failure and five post-deploy skips. Independent review, approved visuals, tester handback and separately authorized device/rollback evidence remain open. The [AS-BUILT checklist](../docs/testing-v04-device.md#as-built-checklist) is not executed.
- The subsequent [regression recheck](SESSIONS/261219-ADM01-Regression-Recheck/TESTING.md) confirmed the delivery remote was still at `08aac8a` and reproduced **75 passed, one failed, five skipped** on Windows. There was no new delivery delta or device evidence.
- Delivery commit `08aac8a` was pulled and reviewed in a separate worktree. Windows PyST found **75 passed, one failed, five skipped**; all 57 iRule stub tests passed. The failure is the existing snapshot POSIX mode assertion, not an effective Windows ACL result. The iRule version header was bumped to `0.4.0.3` on the local review branch and the same regression result was reproduced; this metadata-only checkpoint is not a release or target validation. See [review evidence](SESSIONS/261219-ADM01-v041-Review/TESTING.md) and [MAC-09 feedback](SESSIONS/261219-ADM01-v041-Review/FEEDBACK.md).
- At this checkpoint, pre-existing-block discovery and the duplicate Decision-42 headings were unresolved. See the current phase and [design](DESIGN.md#decision-42-cross-vip-block-preference) for their subsequent reconciliation; target compile and runtime evidence remain open.
- This checkpoint was prepared on `feature/v0.4-policy-control`, based at `6862500`; verify current commit and publication status using Git. The previous source at `85b1c35de6da2e074a5be7291435e215052292c2` (blob SHA-256 `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`) passed verify-only compilation, but that result does not cover the timer or cross-VIP preference changes. The candidate supports WARN_ONLY, LOCAL_ONLY and GLOBAL through shared settings and per-VIP overrides; GLOBAL honors destination exceptions. The full local PyST suite passes 76 tests with five post-deploy tests skipped and zero failures, including 57 iRule Tcl-stub tests. No target compile or runtime test of the changed source has been performed.
- The [owner's decisions](SESSIONS/261216-acceptance-discovery-gap-analysis/README.md#owner-decisions-261217-for-the-delivery-agent) and [HA direction](SESSIONS/261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question) are reflected in the [specification](SPEC-v0.4.x.md), [design decisions](DESIGN.md#decision-40-timers-and-reset-scope) and [evidence matrix](ACCEPTANCE-v0.4.x.md). Independent warning review identified that untouched pre-existing blocks cannot be discovered by the new index; this remains an open detection gap, not proof that no other VIP is affected. Performance budget and short throttle are deferred to v0.4.2; notifications remain in v0.4.1. Reset-selector implementation is separate and remains untouched. Per the owner's direction, Windows snapshot handling is left to the Windows agents.
- **Next:** the owner requested commit and push of the development handoff; verify publication using Git. A read-only pre-wrap review found no additional high-confidence timer or cross-VIP defects beyond the documented discovery gap. Target compilation and runtime validation require separate authorization. The reported live deployment identity is still unverified; only the QA candidate hash is available in the referenced session. Final delivery still needs all remaining implementation, complete regression, final-candidate independent review, approved visuals, tester handback and authorized device/rollback evidence. The [AS-BUILT checklist](../docs/testing-v04-device.md#as-built-checklist) is not executed. No deployment was performed.
**Working-tree provenance:** The edits to `src/iRule-SwagWAF.tcl` and `tests/python/test_irule_vip_isolation.py` originated as exploratory assistant work, not as the independently tested candidate or an accepted delivery. The owner explicitly authorized wrapping and pushing this scoped timer work for review on 261223; commit `6b248f0` is published, remains unverified, and is not release/deployment approval. The unrelated redaction README hunk and untracked QA helper/credential artifacts remain excluded.

## Earlier phase: early QA handoff preparation
- The development snapshot `d22211639d9d68650c79d38c93ea07fdb1658fcf` was on `feature/v0.4-policy-control`. At that checkpoint, the [early QA handoff](SESSIONS/261217-v041-qa-preflight/README.md) separated optional, separately authorized compile and offline testing from the code-complete final handback. The [acceptance matrix](ACCEPTANCE-v0.4.x.md) and remaining gates still apply.
- The owner requested a wrap and commit of the QA documentation refresh. This is historical checkpoint context; see the current phase above for subsequent publication and tester results. Remaining implementation, final review, approved visuals and acceptance stay open.

## Earlier phase: MAC-09 development checkpoint preparation, 261219
- This checkpoint was prepared on `feature/v0.4-policy-control`, based at `6862500`; verify current commit and publication status using Git. The previous source at `85b1c35de6da2e074a5be7291435e215052292c2` (blob SHA-256 `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`) passed verify-only compilation, but that result does not cover the timer or cross-VIP preference changes. The candidate supports WARN_ONLY, LOCAL_ONLY and GLOBAL through shared settings and per-VIP overrides; GLOBAL honors destination exceptions. The full local PyST suite passes 76 tests with five post-deploy tests skipped and zero failures, including 57 iRule Tcl-stub tests. No target compile or runtime test of the changed source has been performed.
- The [owner's decisions](SESSIONS/261216-acceptance-discovery-gap-analysis/README.md#owner-decisions-261217-for-the-delivery-agent) and [HA direction](SESSIONS/261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question) are reflected in the [specification](SPEC-v0.4.x.md), [design decisions](DESIGN.md#decision-40-timers-and-reset-scope) and [evidence matrix](ACCEPTANCE-v0.4.x.md). Independent warning review identified that untouched pre-existing blocks cannot be discovered by the new index; this remains an open detection gap, not proof that no other VIP is affected. Performance budget and short throttle are deferred to v0.4.2; notifications remain in v0.4.1. Reset-selector implementation is separate and remains untouched. Per the owner's direction, Windows snapshot handling is left to the Windows agents.
- At this checkpoint, pre-existing-block discovery and duplicate Decision-42 headings remained open. The current phase supersedes this historical status; target compile and runtime evidence remain open.
- Delivery commit `08aac8a` was pulled and reviewed in a separate worktree. Windows PyST found **75 passed, one failed, five skipped**; all 57 iRule stub tests passed. The failure is the existing snapshot POSIX mode assertion, not an effective Windows ACL result. The iRule version header was bumped to `0.4.0.3` on the local review branch and the same regression result was reproduced; this metadata-only checkpoint is not a release or target validation. See [review evidence](SESSIONS/261219-ADM01-v041-Review/TESTING.md) and [MAC-09 feedback](SESSIONS/261219-ADM01-v041-Review/FEEDBACK.md).
- The subsequent [regression recheck](SESSIONS/261219-ADM01-Regression-Recheck/TESTING.md) confirmed the delivery remote was still at `08aac8a` and reproduced **75 passed, one failed, five skipped** on Windows. There was no new delivery delta or device evidence.
**Next:** the owner requested commit and push of the development handoff; verify publication using Git. A read-only pre-wrap review found no additional high-confidence timer or cross-VIP defects beyond the documented discovery gap. Target compilation and runtime validation require separate authorization. The reported live deployment identity is still unverified; only the QA candidate hash is available in the referenced session. Final delivery still needs all remaining implementation, complete regression, final-candidate independent review, approved visuals, tester handback and authorized device/rollback evidence. The [AS-BUILT checklist](../docs/testing-v04-device.md#as-built-checklist) is not executed. No deployment was performed.

## Earlier phase: v0.4.1 MAC-09 implementation
- **Active continuation, 261216: not code-complete.** The implementation agent received the acceptance brief. See the [readback and known tensions](SESSIONS/261216-v041-delivery-continuation/README.md#261216-acceptance-to-implementation-readback). The [local protocol](PROTOCOL.md) remains pinned to v0.5. Keep session evidence current at each material checkpoint and preserve the record at wrap.
- **Wrap awaiting review:** `feature/v0.4-policy-control` is based on the published development checkpoint `9a02e6e`. The data-group updater, tests and associated documentation are local changes. Review all changes in GitKraken or GitLens before commit. The earlier push approval covered only that checkpoint. No new push, final review, QA handback or deployment is authorized.
- On 261216 the full offline PyST run on checkpoint `0.4.0.2` discovered 52 tests: 47 passed, five device tests skipped, zero failures/errors, exit 0. Python was 3.12.5 and PyST was 0.1.4. The source SHA-256 before and after the run was `307fcfd837819534a92a0cb2cf38c21b3675ecf0f55fd58cf8b82df03a5282e5`; this identifies the source tested locally, not a compiled or deployed iRule. Unfulfilled requirements and unverified behavior remain in the [acceptance matrix](ACCEPTANCE-v0.4.x.md). After the safe data-group updater slice, a rerun on 261217 01:49:06 UTC discovered 65 tests: 60 passed, five device tests skipped, zero failures/errors (the source hash above predates that slice).

**Acceptance-Criterion-11 [AC-11] Data-group operations (50%, local only):** the [updater](../examples/data-groups/update-dg.py) previews by default with TLS verification enabled. An approved change snapshots an existing destination before one write, compares readback and checks high-availability sync. A missing destination has no snapshot. The [test record](SESSIONS/261216-v041-delivery-continuation/TESTING.md) explains the in-memory stand-in. Live transport, sync response shape and device behavior remain unverified; `copy-dg` is not implemented.
- The proxy peer/client bypass guard now compares same-family IP addresses rather than relying only on textual equality. A synthetic IPv6 spelling regression failed before the change and passed afterward; comparison failures reject with a bounded diagnostic. Two further [state-identity regressions](SESSIONS/261216-v041-delivery-continuation/README.md#261216-ipv6-state-identity) failed before internal IPv6 normalization and passed afterward. Local stubs cover equivalent spellings, mapped IPv6, route domains and separate address families. Target IP parsing and table behavior remain unverified.
- The [evidence map](ACCEPTANCE-v0.4.x.md#acceptance-matrix) covers all 21 criteria, including missing implementation and decisions. The [AS-BUILT checklist](../docs/testing-v04-device.md#as-built-checklist) is ready for review, not executed. Sequential local tests cannot prove HTTP/2 stream isolation; see [tester preparation](SESSIONS/261216-v041-delivery-continuation/README.md#261216-evidence-and-tester-preparation).
- The owner requested a reviewable [configuration inventory and timer FAQ](../FAQ.md#what-can-i-configure-in-the-v041-candidate) before wrapping. Its separate Cloudflare, AWS, Azure Application Gateway, F5 ASM and F5 Distributed Cloud columns distinguish documented differences from unknowns. Completion estimates are coarse planning judgments, not test results. Vendor comparisons marked unknown need further research. Fixed versus renewable expiry, accurate remaining time and the violation window remain separate decisions; none was approved by this documentation update. On 261216 the owner lifted the earlier remote-push hold and requested a checkpoint commit and push of the staged work; this is not release or deployment approval.
- The owner requested compact preview/PDF layout and inline documentation changes. The [documentation checkpoint](SESSIONS/261216-v041-delivery-continuation/README.md#261216-documentation-todos-and-responsive-preview) records the completed edits and local checks. The browser fixture fits at tested widths, but actual VS Code and Markdown Preview Enhanced rendering, PDF export and owner visual approval remain unverified.
- **Planning:** the [remaining-work estimate](SESSIONS/261216-v041-delivery-continuation/README.md#261216-estimate-and-parallel-continuation) is a low-confidence 70–154 active bot-hours, including a modest allowance for competitor-informed additions, not a calendar forecast. Parallelize independent slices with explicit file ownership and integrate results before testing; do not imply that additional agents waive owner decisions, target authorization or any acceptance gate.
**Next:** wait for owner review. Block expiry, violation windows, short throttling, control/reset semantics and notification policy still need decisions. All 21 criteria remain open. The final tested commit requires independent review, approved visuals and a code-complete tester handback before authorized device evidence can be collected.

## Earlier implementation checkpoints
- **Incoming handback, 261215:** resume implementation, not deployment. Start with the [independent review wrap and delivery direction](SESSIONS/261215-independent-review-handback/README.md) and Decision-36 in DESIGN. Reviewed source baseline is `4683fb2`; this wrap changes documentation only. The owner closed the proxy-rate decision: trusted proxy input selects the resolved client for throttling, not the proxy collectively. Earlier pending-rate-key and True-Client-IP notes are historical. Device and end-to-end acceptance returns to the independent tester after delivery; no new device authorization is implied.
- The local feature branch is based on `b46b5b3`; accepted policy decisions are recorded in [DESIGN](DESIGN.md) and the [v0.4.x spec](SPEC-v0.4.x.md). The owner selected v0.4.1 as the target; existing branch and document filenames remain unchanged. This does not constitute a release or tag. The owner reports v0.3.8 is deployed in QA and PROD; the exact deployed source has not been independently verified in this session. No device or deployed policy changes have been made here.
- Offline baseline: Python 3.14.3 and PyST 0.1.4 discovered 10 tests; five parser tests passed and five device tests were skipped without authorization. Exit status was 0. This is not device or completion evidence. The exact local command and test IDs are retained in the session workspace.
- The owner cannot authorize this agent to run code on the F5 appliances. Device validation may be handed to another agent; it has not occurred in this session. Per-VIP runtime-state isolation, cold-start behavior, and same-millisecond counting have focused offline Tcl-stub tests; the rest of the feature remains incomplete. See the [acceptance evidence matrix](ACCEPTANCE-v0.4.x.md). Atomicity, device behavior, and performance remain unverified.
- The candidate source-exception implementation has local Tcl-stub tests for observe, trusted-source precedence, malformed records, existing blocks, and cache expiry and refresh. It has not been independently reviewed or compiled on BIG-IP; clock parsing and data-group behavior require target verification. It is not a deployable or code-complete candidate. The owner reaffirmed optional sparse per-VIP settings overrides; this does not approve additional schema details. See the [device test handoff](../docs/testing-v04-device.md) for prospective pass/fail criteria. Load and stress testing are deferred, not waived.
- Latest full offline run, before the handback checkpoint: Python 3.14.3, PyST 0.1.4, `env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 python3 /path/to/ipscan/pyst.py -v --no-spinner`. It discovered 33 tests: 28 passed, five device tests skipped, zero failures/errors, exit 0. The local runner path and discovered test IDs are retained in the restricted session workspace. Skips are not integration evidence.
- The development branch is moving to GPL-3.0-only. The historical v0.3.8 snapshot retains its original MIT notice as historical evidence; previously published versions retain their granted licenses.
- The owner approved rewriting five unpublished checkpoints to correct Git identity metadata and the VIP-isolation checkpoint's co-author trailer. The original history remains on a local backup branch; the rewritten checkpoints preserve their file trees.

## Cloudflare discovery: tester handoff
- **261215 owner clarification, current direction:** Cloud and AppSec confirmed that the approved Cloudflare path injects `X-Client-IP`, not the previously presumed `True-Client-IP`. Direct traffic uses the connection peer for the established backend address; approved Cloudflare traffic uses a validated `X-Client-IP`. Invalid, missing or duplicate required proxy input falls back to the peer with a bounded diagnostic and normal configured rate policy. **Enforcement confirmed 261215:** trusted-proxy DG membership permits the configured client-address input; throttle the resolved client, not the proxy collectively. Untrusted/direct peers retain peer-based throttling. Resolve once per request and reuse for forwarding, identity logs and enforcement; proxy membership must not confer a blanket rate bypass. Logging and other protections remain active. See the spec for consistent violation/block state. The `src` format remains open. Output compatibility must cover `X-Forwarded-For` and the owner's legacy `X-Forward-For`; inventory and formats for other aliases remain open. See [Topic-3 of the spec](SPEC-v0.4.x.md#topic-3-client-identity-and-backend-headers) for trust and test boundaries. The reviewed commit did not implement this input contract; the current uncommitted candidate attempts it.
- **Incident follow-up:** one blocked-request event showed an empty `xff` and `client_xff=(none)`. Its root cause and the backend header on allowed requests are not established. Correlate ingress, raw events, SIEM parsing and backend receipt during authorized testing; a later collector snapshot does not prove the exact incident-time source or profile behavior.
- The owner reported a Cloudflare WAF workaround and requested accelerated validation. Tagged v0.3.8 and the candidate were inspected locally; the deployed source and traffic path were not verified. Tagged v0.3.8 does not log `true_client` and rewrites outbound XFF to the connection peer. The owner subsequently requested the same forwarded address in logs and backend headers, or the peer when no address is forwarded.
- **Historical behavior at `4683fb2`, superseded:** the candidate selected the first incoming XFF address, or the peer if absent or invalid; it normalizes XFF and X-Custom-XFF to that address, logs its source and trust status on each request, and keeps rate enforcement keyed to the peer. Local stubs pass; BIG-IP and backend behavior are unverified. Forwarded XFF is explicitly unverified and can be spoofed, including by a direct client. Downstream security decisions must not treat it as authenticated. Per-request log volume is unmeasured. `True-Client-IP` input and its precedence are not implemented; the owner expects Cloudflare to inject that header.
- **Historical issue, superseded header assumption: `True-Client-IP` is ignored.** On 261215 the owner requested tracking this issue rather than delaying the initial QA/feedback handoff. If that header is present, the candidate still selects XFF or the connection peer; it does not select the value from `True-Client-IP`. The QA/UAT agent should confirm the actual Cloudflare header and traffic path with the cloud team and record the impact on the pilot. Tests requiring this input remain BLOCKED; this is not a waiver of acceptance criteria or production approval.
- Adding Cloudflare ranges to v0.3.8's shared trusted-source group would bypass rate limiting and clear matching source block/violation state across VIPs; it is not a per-VIP observe exception. No live group was changed. See the [Cloudflare discovery and device criteria](../docs/testing-v04-device.md#cloudflare-and-client-address-discovery) before any authorized testing or policy change.
- At the S04 checkpoint, the source and tests described above included later uncommitted changes. The next agent must verify the actual feature-branch HEAD and obtain the reviewed candidate commit or approved transfer, rather than assuming the S04 checkpoint contains the subsequent work. No deployment or security test was authorized for the Mac agent.

## Prior Phase: v0.4.x design review
- Local branch `feature/v0.4-policy-control` starts at 961442e. This is a documentation-only review checkpoint, not a push, implementation or release. See [v0.4.x spec](SPEC-v0.4.x.md) and [discovery/Mac handoff](SESSIONS/261213-v04-discovery/README.md). Accepted choices and unresolved policy/test gates are recorded separately. Next: complete the approved publication checks, then continue from the feature branch. No iRule source, device, policy or infographic changes are included.
- Publication note: legacy handoff IPv4 references were masked under the owner-approved [public redaction rule](PROTOCOL.md#public-documentation-redaction). Versions, documentation examples and historical conclusions were preserved. This is not a complete repository/privacy or Git-history scrub.
- Branch correction: main at 961442e already includes development handoffs after PR #2 merged dev. The older main/dev descriptions below are historical evidence, not the branch state for this feature. Keep closed session records unchanged.

## Prior v0.3.8 development and release evidence
- v0.3.8 is published and tagged. The full `/Common/ADMIN-SwagWAF` rule consumes the canonical trusted-source IP data group, logs structured events through F5 Syslog Forwarding to Sumo Logic, and uses `table lookup -notouch` so blocked retries do not renew the block idle timeout.
- The public `v0.3.8` tag points to a handoff-free snapshot. `main` contains a later cleanup commit removing stale `.HANDOFF` files introduced by the v0.3.7 merge. `dev` retains the complete development handoffs and post-release hardening work.

## Verified v0.3.8 Evidence

- Full-rule save/compile on BIG-IP 17.5, canonical-DG initialization, policy metadata, non-trusted rate limiting, DG readback, and HA sync were verified.
- Sumo received full-rule `TRUSTED_SOURCE` events after cutover.
- Authorized synthetic tests generated `INJECTION_ATTEMPT`, `BLOCKED`, and `BLOCKED_REPEAT` while trusted-source events continued, proving that the exception bypasses rate limiting without bypassing payload inspection.
- A built-in fallback phrase was rejected with HTTP 400. MEDIUM-tier phrases reached the backend with HTTP 404, consistent with the optional tiered jailbreak-pattern DG being absent, uninitialized, or missing those records on this VIP.
- PyST v0.1.4 discovered and ran `tests/python/test_post_deploy.py` through the working `/path/to/ipscan/pyst.py` runtime.
- Five offline parser tests in `tests/python/test_update_dg.py` passed, covering all 68 shipped records, escaped role keys, trusted-source metadata, and rejection of multiline and inline malformed records before destructive replacement.
- A 260731 `tmsh list ltm rule ADMIN-SwagWAF` scrape matched the release source's behavior-critical trusted-source, `-notouch`, timeout, and logging paths. HTML-rendered `&#8212;` sequences in pasted comments were treated as transport substitutions, not source changes.

## v0.3.8.1 Dev Runtime Evidence

- On 260804 the full enforcement barrage (`tests/swagwaf-barrage.sh`) ran against `qa-app-1.example.test` and produced: baseline pass (`404`), injection escalation `400 -> 403 -> 429` (`INJECTION_ATTEMPT -> BLOCKED -> BLOCKED_REPEAT`), a 140-request burst fully rejected while the IP block was active, a clean post-burst request returning `429` (IP-wide block confirmed), and a TLS 1.1 handshake rejection.
- Sumo confirmed the deployed rule emits the v0.3.8.1 per-event `policy` verdicts: `INJECTION_ATTEMPT policy="Threat Level: HIGH"`, `BLOCKED policy="Malicious Payload; Threat Level: HIGH; blocked 600 secs"`, and `BLOCKED_REPEAT policy="Active block; retry after 600 secs"`. The 429 body returned `retry_after: 600`, matching `static::block_seconds`.
- Those enforcement events logged `src=CLIENT-1` on `vip=QA-APP-1-VIP` — the real VPN client, not the shared load-balancer/monitor source (`MONITOR-1`) seen on `TRUSTED_SOURCE` traffic — confirming the verified L4 peer is captured as the true source for directly connecting clients.
- Scope note: this validated direct-client capture and the per-event verdict schema on the live rule. A freshly compiled v0.3.8.1 still needs a controlled save/compile and a genuine proxy-scenario test to exercise `dg_swagwaf_trusted_proxies` XFF-based true-client derivation.
- Committed to `dev` as the v0.3.8.1 checkpoint. Changed paths: `src/iRule-SwagWAF.tcl`, `README.md`, `FAQ.md`, `tests/README.md`, `tests/swagwaf-barrage.sh`, `examples/data-groups/dg_swagwaf_trusted_proxies.conf`, `.gitignore`, and this file.

## Forensic Recovery Status

- No stash, unreachable commit, backup patch, rejected patch, or temporary source file contains missing work.
- The only unreachable Git object is an obsolete README draft superseded by the current README.
- All 22 paths changed by release-prep commit `f87ecf9` remain on `dev`; generated `.pyc`, `.pyo`, and `__pycache__` artifacts were intentionally removed.
- `.HANDOFF/SNAPSHOTS/iRule-SwagWAF-post-QA-260731.tcl` is the deployed v0.3.8 release form, not a backup of the later hardening. The hardening was recovered from the transcript and committed in `f62dfc8`.
- README test inventory and snapshot labeling were corrected during the forensic closeout. No substantive code or test source was found missing.

## Open Items

| ID | Item | Priority | Owner | Notes |
| --- | --- | --- | --- | --- |
| SW-23 | Validate corrected iRule table timeout units | High | Joe | Implemented on `dev`: millisecond timestamp arithmetic is separate from second-based `table` idle timeouts. Save/compile and repeat controlled expiry validation on BIG-IP 17.5 before promotion. |
| SW-24 | Benchmark with and without the iRule | Medium | Joe | Measure latency percentiles, throughput, errors, and TMM/CPU impact where available. |
| SW-25 | Verify optional tiered jailbreak-pattern DG | Low | Joe | Confirm `RULE_INIT` state and MEDIUM/LOW records before requiring tier-specific assertions. |
| SW-26 | Converge or retire `/Common/Admin-SwagWAF_lite` | Medium | Owner TBD | The independent variant must not gain a separate trusted-source policy. |
| SW-27 | Build selective public v0.3.8 release commit | Complete | Agent/Joe | Published tag `v0.3.8` without `.HANDOFF`; stale handoffs were subsequently removed from `main`. |
| SW-28 | Normalize the structured event envelope | Complete (dev) | Agent/ISA | Implemented on `dev`: every HTTP event logs one canonical `$swag_ctx` field set (`src`/`true_client`/`xff`/`client_xff`/`dst`/`vip`/`method`/`uri`) plus `policy`; injection `BLOCKED` events gained the missing `method`/`uri`. TLS handshake and response events keep their own field set because they fire outside the HTTP request context. Save/compile on BIG-IP 17.5 before promotion. |
| SW-29 | Repeat controlled block-expiry validation | Medium | Joe | Sumo identified the synthetic source as `CLIENT-2`; access later returned, but a VPN source change was not ruled out. Record source before block, during retry, and after expiry. |
| SW-30 | Decide whether XFF-derived `true_client` drives enforcement | High | Joe/ISA | `dev` derives `true_client` from the left-most XFF only when the L4 peer is in optional `/Common/dg_swagwaf_trusted_proxies`, and uses it for LOGGING only. Open policy question: if real user traffic arrives through a proxy that is also a trusted source, those users currently bypass rate limiting entirely. Decide whether rate-limit keys and trusted-source matching should switch from the L4 peer to `true_client`. Do not change enforcement without ISA sign-off and device validation. |
| SW-31 | Validate left-to-right XFF `true_client` capture behind a real proxy | High | Joe | Not started. Stand up a Podman + NGINX reverse proxy in front of the SwagWAF VIP with `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;`. Add the proxy egress IP to `/Common/dg_swagwaf_trusted_proxies` and re-init the rule. Positive test: send a spoofed left-most XFF (e.g. `1.2.3.4, <proxy>`) and confirm SIEM shows `true_client=1.2.3.4` with `src=<proxy>`. Negative test: remove the proxy from the DG and confirm `true_client` falls back to the verified L4 peer (XFF ignored). This proves the v0.3.8.1 proxy-scenario path that the 260804 direct-client barrage did not exercise. |

## Provisional Expiry Evidence

The 260731 Sumo query separated trusted monitor sources from the synthetic client. The monitor addresses `MONITOR-2`, `MONITOR-3`, and `MONITOR-1` emitted named trusted policies; synthetic tests came from untrusted source `CLIENT-2` with `policy=N/A` and generated two `INJECTION_ATTEMPT`, one `BLOCKED`, and two `BLOCKED_REPEAT` events. Access to `qa-app-1.example.test` later returned. This is consistent with block expiry and `-notouch`, but remains provisional because the VPN reconnect may have changed the client address.

## Release Decision

Plain `v0.3.8` is published. Keep `.HANDOFF` on `dev`; do not add it back to `main` or future public release trees.

## Historical Next Action (v0.3.8.1)

Save/compile v0.3.8.1 on BIG-IP 17.5 (SW-23), then run the SW-31 Podman + NGINX proxy harness to validate left-to-right XFF `true_client` capture, and complete SW-29 controlled expiry testing on `dev`. Do not change enforcement keying (SW-30) without ISA sign-off.
