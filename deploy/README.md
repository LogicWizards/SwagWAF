# Standalone SwagWAF deployment

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Pinned standalone CLI, offline plan and guarded live actions.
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
| Approved ownership and safety contract | [Decision-44](../.HANDOFF/DESIGN.md#decision-44-standalone-deployment-and-dashboard-ownership) |
| Delivery evidence and current limitations | [Delivery session](../.HANDOFF/SESSIONS/261229-ADM01-Standalone-Delivery/README.md) |
| Five bounded canary cases | [Test procedure](../tests/README.md) |
| Shared F5 library implementation | [A2M8-F5 consolidated API library](https://github.com/LogicWizards/a2m8-f5/blob/eacd9d6851f85e85946e91d28c428a0a63d8db5f/pwsh/Functions-F5API-Libs-v0.4.ps1) (to-be: local commit not pushed) |

## Readiness

This is an experimental standalone CLI, **not approved for live execution**. `Apply` and `Restore` are disabled until authoritative consumer discovery and target interoperability are verified; the experimental switch cannot enable them. Its SSH/TMSH adapter has synthetic tests only; actual device output, compile behavior, cleanup, HA, effective ACL and interoperability remain unverified. It models a selected rule, its VIP's ordered attachments and that VIP's internal String settings group only. It does not create/update shared defaults, trusted-source/proxy groups or the tiered-pattern group needed by some tests. Another VIP with any attached rule blocks the conservative guard; the guard does not prove that other object types cannot consume a group. It is not a full shared-DG migration tool.

PowerShell 7.4+, Git and Posh-SSH **3.1.1** are required. Posh-SSH is loaded only for a live operation. Every live action requires the explicit `-EnableExperimentalLiveTransport` switch in addition to the separately approved scope; the switch is not approval. Provide the SHA-256 SSH host-key fingerprint from an independent trusted channel; the script never accepts an unknown host automatically. Credential acquisition occurs only for a live action: pass an in-memory `PSCredential`, or explicitly provide an existing Windows Credential Manager helper and target. The helper returns a managed plaintext string temporarily; clearing references does not guarantee memory zeroization. Never put passwords in command arguments or evidence.

## Build a portable local bundle

From the SwagWAF checkout, supply any local Git repository containing the pinned F5 commit. The builder reads the committed Git blob, verifies its SHA-256 and creates a new output directory; it refuses to overwrite an existing one. The resulting directory contains the CLI, exact library blob, this README and a manifest. No dashboard or toolkit checkout is needed to run it afterward, but Git and the relevant SwagWAF commit remain necessary to construct a candidate-bound plan.

```powershell
pwsh -File .\deploy\Build-SwagWafStandalone.ps1 -F5Repository <f5-git-repo> -OutputDirectory <new-bundle-directory>
```

Pinned A2M8-F5 commit: `eacd9d6851f85e85946e91d28c428a0a63d8db5f`; consolidated API blob SHA-256: `a672e90086f6fc260da0d20d0f5a3136cf0a5930e861cdb336ff96d1c1879ddf`. The bundle includes the complete API library, not the earlier object-only subset; its additional legacy entry points are not certified for live use. This commit is local and not yet available to other users until reviewed and published through its own repository. The public distribution mechanism, source rights and dependency licensing review remain open; the bundle is not a published release.

## Operation contract

All state, plan and checkpoint files contain device configuration. Use a pre-existing, private Windows directory with a protected ACL owned by the current user, SYSTEM or local administrators; the library checks it and refuses overwrite. Its descriptor checks are not proof of effective privacy in every Windows configuration. Keep files out of Git and logs.

| Action | Required inputs | Effect |
|---|---|---|
| `Discover` | HostName, HostKey, Vip, Rule, StatePath, approved in-memory credential/provider | Read-only SSH inventory, protected state file; no inferred absence on error |
| `Plan` | StatePath, ChangesPath, PlanPath, Repository, full Commit, explicit AttachIndex; optional ReplaceRule | Offline exact-blob candidate and settings plan; no credential/network |
| `Apply` | PlanPath, reviewed ExpectedPlanId, HostName, HostKey, CheckpointPath, credential | **Disabled:** intended scoped writes, drift checks and per-object readback |
| `Verify` | PlanPath, ExpectedPlanId, HostName, HostKey, credential | Read-only comparison to planned objects; not HTTP or release acceptance |
| `Restore` | Original apply PlanPath, ExpectedPlanId, HostName, HostKey, new CheckpointPath, credential | **Disabled:** intended scoped restoration with conflict checks |

The approved candidate is fixed to revision `0.4.1-rc.261224.1`, source SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f` and its build marker. `ChangesPath` is a JSON object with supported setting names and string values, for example `{"canary_build_header":"1"}`. Numeric settings must be positive integer strings; `cross_vip_action` is restricted to `WARN_ONLY`. Null/deletion is not exposed by the product CLI. If the VIP already has attachments and the candidate is not among them, the CLI requires explicit replacement of one selected existing rule; insertion alongside existing rules is intentionally unsupported until older enforcement can be identified reliably. Use the complete reviewed plan, not just its hash, to approve the exact targets, records, ordered attachment slot, before-state and recovery outcome.

Before any real run: obtain scoped device/credential/change and traffic approvals; establish original state, consumers, HA/control and rollback ownership; review the plan; verify device readback and HTTP marker; arrange required backend/SIEM observations and fixtures; record cleanup and residual state. No auto-sync, automatic save, broad table clear, retry after ambiguous mutation or assumption that a simulated pass is device acceptance.
