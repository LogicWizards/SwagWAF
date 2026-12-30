# Standalone deployment delivery: offline checkpoint

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Pinned standalone CLI and generic SSH adapter; live writes blocked.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# STATUS: OFFLINE CHECKPOINT; LIVE DEPLOYMENT NOT READY
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Standalone CLI, packaging and limitations | [Deployment README](../../../deploy/README.md) |
| Test results | [TESTING.md](TESTING.md) |
| Approved design and owner boundaries | [Decision-44](../../DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Prior design handoff | [AutoExec.Bot.md](../261228-ADM01-Standalone-Deployment-Design/AutoExec.Bot.md) |
| Existing F5 library destination | [F5 v0.4 library](https://dev.azure.com/FITCloudServices/Automation/_git/F5?path=/pwsh/Functions-F5API-Libs-v0.4.ps1&version=GBfeature/261229-ssh-object-deployment) (to-be: local branch not pushed) |
| Canary test contract | [Tests README](../../../tests/README.md) |

## Current facts

The SwagWAF feature branch `feature/261228-standalone-canary-deployment` started at design commit `4aa9b84`. The owner approved carrying forward only the earlier uncommitted F5 object-library/test baseline into a separate F5 worktree; the original checkout and its unrelated IaC/parked edits remain untouched.

The F5 feature branch `feature/261229-ssh-object-deployment` has two local commits: `b4d5ec9` imports the prior core and adds a synthetic-tested SSH adapter; `5af7168f70be0669882265e3ae504698a19a22b1` replaces an unsafe text-based consumer heuristic with a conservative other-VIP rule guard. Its exact library Git blob SHA-256 is `f1bdab7becc911649174d992cb730c6a4b33575a38fcfd87af3999f8b7cfa01f`; the SwagWAF bundle builder pins both commit and blob, without maintaining another engine.

The product CLI builds exact-candidate plans offline, preserves unrelated per-VIP String-group records, requires explicit replacement for a VIP with existing rule attachments, and fails on invalid settings or a modified dependency. It includes experimental read-only discovery/verify entry points, credential-provider integration and intended apply/restore wiring. **Apply and restore are disabled**, including when experimental transport is explicitly enabled, because authoritative consumer discovery and target interoperability have not been established. This is not a deploy-ready CLI.

## Validation and findings

Final offline results: generic F5 PSST **24/24**, SwagWAF package/plan PSST **7/7**, and focused canary PyST **13 passed/five skipped**. Tests use synthetic transport and a real committed iRule blob; no live credentials, device, traffic, sync, save or IIS operation occurred. The complete original Windows suite was not rerun and its snapshot failure remains open. See [TESTING.md](TESTING.md).

The first candidate-plan attempt failed because the CLI searched for an HTTP-style combined header string while the iRule emits name and value as separate Tcl arguments. The owner approved correcting the source marker match; the exact candidate SHA-256 and revision checks remain unchanged. A later test fixture needed an explicit replacement after adding the double-enforcement guard; the owner approved the fixture correction.

The prior adapter's scan for literal `class` in other rules could miss dynamically constructed Tcl. The owner approved the conservative replacement: any other VIP with an attached rule blocks the plan. This can block a production cluster even when the chosen VIP is otherwise isolated and still does not establish all non-VIP consumers. Real TMSH output, source normalization, absence diagnostics, HA behavior, temporary-file cleanup, complete consumer discovery and secure snapshot effective access remain unverified. Keep live mutation disabled.

## Next delivery work

1. Review the F5 and SwagWAF feature commits, including dependency license/distribution and exact pinned hashes. Publish each repository only under separate approval; until then the pinned F5 commit is unavailable to other clones.
2. Obtain owner-approved read-only management/credential scope and independently verified SSH host key. Collect sanitized, bounded real-device fixtures without mutation; reconcile source, attachment order, DG presence/consumers and both HA members. Do not query AD/LDAP.
3. Implement and test authoritative consumer coverage and target-specific parser/SSH interoperability. Verify private checkpoint effective access and temporary staging cleanup. Reassess the broad other-VIP block without inferring safety from Tcl text.
4. With explicit change/traffic approval and a reviewed complete canary/recovery plan, enable and validate scoped apply/restore, readback and marker. Prepare required shared groups/fixtures through an approved path; this CLI currently handles only the per-VIP String group.
5. Run clean-only preflight and five bounded observer-backed cases; run complete offline/device regression and record the Windows snapshot failure separately. Restore/verify scoped recovery, control health and residual state.
6. Separately relocate dashboard-only assets to the assigned dashboard/toolkit repository and connect its server-side adapter to the proven library. The current dashboard remains a simulation.

No automatic sync, broad state clear, Git push, merge, or release acceptance occurred. Continue using the assigned `ADM01.QA` terminal and stop/ask on issues.
