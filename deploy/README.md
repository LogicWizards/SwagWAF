# Standalone SwagWAF deployment

```
# --------------------------------------------------------------------------
# NOTES: README.md
# --------------------------------------------------------------------------
# ABSTRACT: Pinned standalone CLI, offline plan and guarded live actions.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261231 BY: Joe Negron - LogicWizards - repin candidate to rc.261231.1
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
| Shared F5 library implementation | [A2M8-F5 consolidated API library](https://github.com/LogicWizards/a2m8-f5/blob/a7624729b62bce1df6307a35db930dca237a4124/pwsh/Functions-F5API-Libs-v0.4.ps1) (to-be: local commit not pushed) |

## Readiness

This is an experimental standalone CLI. `Apply` and `Restore` remain disabled pending target interoperability and consumer checks; the experimental switch cannot enable them. `Preflight` verifies the reviewed before-state, compiles the exact candidate without merging it, and rereads the before-state. The SSH/TMSH adapter has synthetic tests only; actual device output, compile behavior, temporary-file cleanup, HA and effective ACLs remain unverified. A rule-only plan can leave the VIP's settings group unchanged even if other VIPs might use it. Potential group consumers still block group changes, and a candidate rule attached to another VIP still blocks the plan. Non-VIP and indirect consumers are not proven by this inventory. Shared defaults, trusted-source/proxy groups and tiered-pattern provisioning are out of scope.

**Canary AS-BUILT (2027-01-01T02:51Z):** `0.4.1-rc.261231.1` is live on the one canary VIP as `iRule-SwagWAF_rc261231_1`. It was staged and swapped over iControl REST with a password credential, and its hash and attachment readbacks match. With the tiered pattern DG deployed, the clean, client-XFF, LOW, MEDIUM and HIGH live cases all passed. This release resolves the DG per request, because the one-time `RULE_INIT` gate missed a DG deployed after the rule. Do not stage the old `0.4.1-rc.261224.1` pin, because its `RULE_INIT` overwrites a static used by another VIP's rule. This CLI pins `0.4.1-rc.261231.1`. Apply/Restore stay disabled until the REST writer used for the canary is productized and tested. See [current evidence](../.HANDOFF/SESSIONS/261230-ADM01-Deploy-Script-QA/TESTING.md#final-run-summary).

PowerShell 7.4+, Git and Posh-SSH **3.1.1** are required. Posh-SSH is loaded only for a live operation. Every live action requires the explicit `-EnableExperimentalLiveTransport` switch in addition to the separately approved scope; the switch is not approval. Provide the SHA-256 SSH host-key fingerprint from an independent trusted channel; the script never accepts an unknown host automatically. Credential acquisition occurs only for a live action: pass an in-memory `PSCredential`, or explicitly provide an existing Windows Credential Manager helper and target. The helper returns a managed plaintext string temporarily; clearing references does not guarantee memory zeroization. Never put passwords in command arguments or evidence.

## Build a portable local bundle

From the SwagWAF checkout, supply any local Git repository containing the pinned F5 commit. The builder reads the committed Git blob, verifies its SHA-256 and creates a new output directory; it refuses to overwrite an existing one. The resulting directory contains the CLI, exact library blob, this README and a manifest. No dashboard or toolkit checkout is needed to run it afterward, but Git and the relevant SwagWAF commit remain necessary to construct a candidate-bound plan.

```powershell
pwsh -File .\deploy\Build-SwagWafStandalone.ps1 -F5Repository <f5-git-repo> -OutputDirectory <new-bundle-directory>
```

Pinned A2M8-F5 commit: `a7624729b62bce1df6307a35db930dca237a4124`; consolidated API blob SHA-256: `e9ce011036dac5d4523bd1e579155fbf4c7d8503f31a10ef90d672fdfd569b2c`. The bundle includes the complete API library, not the earlier object-only subset; its additional legacy entry points are not certified for live use. This commit is local and not yet available to other users until reviewed and published through its own repository. The public distribution mechanism, source rights and dependency licensing review remain open; the bundle is not a published release.

## Operation contract

All state, plan and checkpoint files contain device configuration. Use a pre-existing, private Windows directory with a protected ACL owned by the current user, SYSTEM or local administrators; the library checks it and refuses overwrite. Its descriptor checks are not proof of effective privacy in every Windows configuration. Keep files out of Git and logs.

| Action | Required inputs | Effect |
|---|---|---|
| `Discover` | HostName, HostKey, Vip, Rule, StatePath, approved in-memory credential/provider | Read-only SSH inventory, protected state file; no inferred absence on error |
| `Plan` | StatePath, ChangesPath, PlanPath, Repository, full Commit, explicit AttachIndex; optional ReplaceRule | Offline exact-blob candidate and settings plan; no credential/network |
| `Preflight` | PlanPath, reviewed ExpectedPlanId, HostName, HostKey, credential | Compare before-state, stage a temporary rule file for verify-only compilation (no merge) and compare before-state again |
| `Apply` | PlanPath, reviewed ExpectedPlanId, HostName, HostKey, CheckpointPath, credential | **Disabled:** intended scoped writes, drift checks and per-object readback |
| `Verify` | PlanPath, ExpectedPlanId, HostName, HostKey, credential | Compare the local after-state and report manual-sync state; not HA peer, HTTP or release acceptance |
| `Restore` | Original apply PlanPath, ExpectedPlanId, HostName, HostKey, new CheckpointPath, credential | **Disabled:** intended scoped restoration with conflict checks |

The offline plan pin is revision `0.4.1-rc.261231.1`, source SHA-256 `6fd53a692c6c3cf4b025639597de9fa5b44d5fa92427accfb4a98e127f3e7df7` (Git blob bytes, no trailing newline) and marker `X-SwagWAF-Build: v0.4.1-rc.261231.1`; it matches the rule live on the canary. `ChangesPath` is a JSON object with supported setting names and string values, for example `{"canary_build_header":"1"}`. Numeric settings must be positive integer strings; `cross_vip_action` is restricted to `WARN_ONLY`. Null/deletion is not exposed by the product CLI. If the VIP already has attachments and the candidate is not among them, the CLI requires explicit replacement of one selected existing rule; insertion alongside existing rules is intentionally unsupported until older enforcement can be identified reliably. Use the complete reviewed plan, not just its hash, to approve the exact targets, records, ordered attachment slot, before-state and recovery outcome.

Before any real run: obtain scoped device/credential/change and traffic approvals; establish original state, consumers, HA/control and rollback ownership; review the plan; verify device readback and HTTP marker; arrange required backend/SIEM observations and fixtures; record cleanup and residual state. No auto-sync, automatic save, broad table clear, retry after ambiguous mutation or assumption that a simulated pass is device acceptance.
