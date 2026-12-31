# AutoExec: deployment delivery and QA return

```
# --------------------------------------------------------------------------
# NOTES: AutoExec.Bot.md
# --------------------------------------------------------------------------
# ABSTRACT: Delivery-agent continuation from offline QA to evidence-based review.
# CREATED: 261230 BY: Joe Negron - LogicWizards
# UPDATED: 261230 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# STATUS: HANDOFF; LIVE OPERATIONS REQUIRE SCOPED AUTHORIZATION
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| QA assessment and owner intent | [README.md](README.md) |
| Offline results and limitations | [TESTING.md](TESTING.md) |
| Subsequent Windows snapshot fix and limits | [Snapshot fix](../261230-ADM01-Windows-Snapshot-Fix/README.md) |
| Deployment contract | [Deployment README](../../../deploy/README.md) |
| Canary cases and observation contract | [Tests README](../../../tests/README.md) |
| Device procedure and AS-BUILT checklist | [Device testing](../../../docs/testing-v04-device.md) |
| Project roles and handoff rules | [Protocol](../../PROTOCOL.md) |

## Start

The goal is to test the deployment scripts end to end and then observe the iRule's expected behavior on the canary using synthetic test traffic. Start from the QA handoff, identify the exact tested source and preserve branch boundaries. The product and shared-library suites passed offline; live Apply and Restore remain disabled, so this is not a deploy-ready acceptance.

**Status:** Use the [latest testing evidence](TESTING.md#final-run-summary). `0.4.1-rc.261230.1` is live on the canary VIP and passed its clean and HIGH checks. For AS-BUILT updates, record the new rule name and live results, and note that the CLI pin and Apply/Restore are still pending the committed source. The canary change was config-synced at 12:35Z and confirmed `In Sync`.

## Delivery sequence

1. Review the current deployment code, shared toolkit, focused test results and unresolved consumer-discovery, target-interoperability and recovery gaps. Review the subsequent Windows snapshot fix and its effective-access and trusted-parent limits. Use the existing implementation and add focused coverage for any approved fix; do not defeat a guard or represent mock behavior as device evidence.
2. Before device access or traffic, confirm the approved target and operations, change window, exact candidate and transfer bytes, affected consumers and HA/control scope, observers, limits, stop conditions and rollback owner. Preserve source, attachment order and applicable group state or confirmed absence. Do not perform ad-hoc LDAP/AD queries.
3. Within the approved scope, exercise the reviewed deployment path, compile and read back the exact candidate and configuration, and verify recovery. Stop on ambiguous writes or mismatches; do not silently retry through another transport, sync broadly or clear unrelated state.
4. Run the clean canary preflight first, then the applicable bounded synthetic-traffic cases with actual backend and SIEM observations where required. Record expected and observed behavior, skipped or blocked cases, residual state, rollback and cleanup. The iRule is not accepted merely because a script exits successfully or a marker appears.
5. Update the AS-BUILT from actual recorded work, not planned or synthetic-only results. Hand the candidate, complete test report, scope, limitations and evidence references to GPT6 for independent review and the README/cheatsheet infographic updates. Return the resulting review and artifacts to ADM01 for QA.

## Branch and publication boundary

The owner proposes reviewed integration into `dev`, with QA/UAT branches for point-in-time versioning. Confirm the chosen PR merge method and promotion boundaries before integration; no merge, history rewrite, push or device operation is authorized merely by this handoff. Keep this QA session and delivery changes distinct.
