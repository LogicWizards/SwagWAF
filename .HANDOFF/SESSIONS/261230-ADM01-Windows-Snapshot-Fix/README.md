# Windows snapshot fix and canary continuation

```
# --------------------------------------------------------------------------
# NOTES: README.md
# ABSTRACT: Windows snapshot ACL fix and remaining deployment gates.
# CREATED: 261230 BY: Joe Negron - LogicWizards
# UPDATED: 261230 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| Current test results and limitations | [TESTING.md](TESTING.md) |
| Previous Windows failure | [Windows regression](../261228-ADM01-Windows-Regression/TESTING.md) |
| Deployment QA and delivery return | [Deployment QA](../261230-ADM01-Deploy-Script-QA/README.md) |
| Updater and Windows policy | [Data-group guide](../../../examples/data-groups/README.md#automation--update-dgpy) |
| Live readiness and action guards | [Deployment README](../../../deploy/README.md#readiness) |
| Device scope and AS-BUILT checklist | [Device test handoff](../../../docs/testing-v04-device.md#as-built-checklist) |

## Result

On local branch `bugfix/261230-windows-snapshot-acl`, based on `6f40351f143d30fd21b7c4831d937f36d09b4785`, the updater creates Windows snapshot directories and files with protected current-user/SYSTEM/Administrators ACLs and rejects an existing directory outside that policy. It never silently changes existing directory permissions. Snapshot-only and apply report snapshot failures, and apply stops before a device mutation.

The original Windows mode assertion was inappropriate on Windows; it remains on POSIX. Independent Windows descriptor checks replace it on Windows. The tested descriptors and failure paths do not prove effective privacy against every principal or guarantee safety against concurrent replacement by someone with access to the parent. Use a trusted parent; the parent must already exist on Windows. No device has been queried.

The full current offline Windows run passed with five live cases skipped. See [TESTING.md](TESTING.md) for precise counts, environment, runtime limitations and exclusions. These changes and the earlier deployment QA handoff remain uncommitted for review.

[PR #4](https://github.com/LogicWizards/SwagWAF/pull/4) merged the earlier canary-test, dashboard, deployment-design and offline-integration commits into `dev` as `035e5f1`, and `UAT` was cut from that commit. These snapshot changes were not part of PR #4; they were moved onto `bugfix/261230-windows-snapshot-acl-2` from `dev` and the full offline suite was rerun there (114 passed, 0 failed, 5 live skips) before a follow-up PR. The toolkit is a separate repository: its `techdebt/261229-Liberate-Libs-v0.4` branch was not present on its remote when checked and cannot be included in the SwagWAF PR.

## Continuation

The existing [canary handback](../261228-ADM01-Canary-Tests/README.md) already identifies the dedicated IIS-backed canary, cached attachment discrepancy and frozen source. Reuse its restricted cache and evidence rather than asking the owner to recreate known details. The disabled Apply/Restore guard is unchanged. Before enabling or using live transport, resolve authoritative consumer discovery and target-specific SSH/TMSH/readback/recovery behavior, and reconcile what the existing restricted records actually establish about device/HA targets, read/write scope, host-key provenance, window, canary/control, synthetic traffic and observers, rollback ownership and stop/cleanup conditions. Follow the [device checklist](../../../docs/testing-v04-device.md#as-built-checklist); do not put credentials, hostnames, addresses or raw logs in this repository or chat. Record an AS-BUILT only after actual operations, then return it for the requested GPT6 and visual review.
