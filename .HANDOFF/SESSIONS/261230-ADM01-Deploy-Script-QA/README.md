# Deployment script QA and delivery handoff

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline deployment checks and the delivery-to-review handoff.
# CREATED: 261230 BY: Joe Negron - LogicWizards
# UPDATED: 261230 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# STATUS: OFFLINE CHECKS PASS; LIVE DEPLOYMENT BLOCKED
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| Results, command and limits | [TESTING.md](TESTING.md) |
| Delivery agent start and return contract | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Deployment CLI and current gates | [Deployment README](../../../deploy/README.md) |
| Expected canary behavior | [Self-canary tests](../../../tests/README.md) |
| Device procedure and AS-BUILT checklist | [Device test handoff](../../../docs/testing-v04-device.md) |
| Current project state | [STATE.md](../../STATE.md) |

## Situation and background

The owner requested testing the deployment scripts in `ADM01.QA`, followed by a delivery-agent handoff, actual canary observations, an evidence-based AS-BUILT, independent GPT6 review, README and cheatsheet infographic updates, and a return to QA. The desired future outcome is to deploy the selected iRule and assess real behavior using synthetic test traffic; offline test doubles alone do not satisfy that goal.

The original offline run used `qa/261230-canary-source-reconciliation` at `6f40351f143d30fd21b7c4831d937f36d09b4785` and committed iRule `0.4.1-rc.261224.1`, SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. The Windows worktree uses CRLF; compare the committed Git blob, not checkout bytes. Do not stage this source: its `RULE_INIT` writes a static used by another VIP's attached iRule.

## Assessment

- **Offline PASS:** 80 Tcl tests on draft `0.4.1-rc.261230.1`; earlier toolkit PSST 42/42 and product PSST 8/8 against the old candidate. Commands and limits are in [TESTING.md](TESTING.md).
- **Live DEPLOYED (12:28Z):** After the owner's HA sync, the canary VIP runs `0.4.1-rc.261230.1` (`iRule-SwagWAF_rc261230_1`) with matching readbacks. The clean GET and static-fallback HIGH rejection passed; XFF, LOW and MEDIUM were skipped for missing evidence prerequisites. The cluster was config-synced at 12:35Z and confirmed `In Sync`. See [TESTING.md](TESTING.md#final-run-summary).
- **Windows snapshot:** The [snapshot fix](../261230-ADM01-Windows-Snapshot-Fix/README.md) addresses the earlier offline failure with documented ACL limitations.

## Recommendation and handback

Start with [AutoExec.Bot.md](AutoExec.Bot.md). The delivery agent should use the existing toolkit and product code to resolve or disposition the live-readiness blockers, without bypassing safeguards. Obtain the concrete authorized canary scope before device operations. Record observed deployment and recovery before describing an AS-BUILT; then arrange GPT6 review, README and cheatsheet infographic updates, and return the evidence and unresolved items to ADM01 for independent QA.

The owner also proposed flattening reviewed improvements into `dev` and using QA/UAT branches for point-in-time versions. At the tested checkpoint, local `dev` was an ancestor of this branch, which was eight commits ahead; the locally stored `origin/dev` reference equaled local `dev`, without a new fetch. Choose and approve the PR/merge and promotion strategy before changing branches or history. No integration was performed in this session.
