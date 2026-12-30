# Design: SwagWAF

```
# --------------------------------------------------------------------------
# NOTES:    DESIGN.md
# --------------------------------------------------------------------------
# ABSTRACT: Append-only architectural decisions for SwagWAF enforcement,
#     trusted-source governance, logging, and rule-variant convergence.
# CREATED:  260730 BY: JN
# UPDATED:  260730 BY: JN
# UPDATED:  261213 BY: Copilot-SDK.VSCode::SwagWAF - accepted v0.4 design scope
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - project agent workflow
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - clarify decision title
# UPDATED:  261228 BY: Joe Negron - LogicWizards - standalone deployment ownership
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Latest deployment ownership and standalone contract | [Decision-44](#decision-44-standalone-deployment-and-dashboard-ownership) |
| Design wrap and delivery scope | [Standalone deployment session](SESSIONS/261228-ADM01-Standalone-Deployment-Design/README.md) |
| Delivery self-bootstrap | [AutoExec.Bot.md](SESSIONS/261228-ADM01-Standalone-Deployment-Design/AutoExec.Bot.md) |
| Existing policy and release criteria | [Specification](SPEC-v0.4.x.md) |
| Existing generic library source | [F5 v0.4 library](https://dev.azure.com/FITCloudServices/Automation/_git/F5?path=/pwsh/Functions-F5API-Libs-v0.4.ps1&version=GBdev) (to-be: current local changes are not verified published) |
| Toolkit integration boundary | [a2m8-f5 state](https://github.com/LogicWizards/a2m8-f5/blob/main/.HANDOFF/STATE.md) |

## D-01: One Canonical Trusted-Source Policy
- All supported SwagWAF variants consume `/Common/dg_swagwaf_trusted_sources`.
- Independent inline IP lists or per-variant trusted-source data groups are prohibited.
- They create divergent policy, duplicated approvals, and exponential deployment states.
- The canonical object is an internal BIG-IP `type ip` data group. Records may be hosts or CIDRs. Record values contain policy metadata such as:

```text
owner=NOC;service=WUG;ticket=CHG0123456;expires=2026-12-31
```

## D-02: Stable Enforcement, Mutable Policy
- The iRule owns mechanics; the DG owns exceptions. Adding, changing, or deleting an exception must not require an iRule edit or rule reload. The initial POC modifies only the full rule. The lite variant is intentionally left unchanged until its owner agrees to consume the canonical policy.

## D-03: Trusted Means Rate-Limit Bypass Only
- A trusted source bypasses request-rate accounting and active rate-limit blocks. TLS
enforcement, XFF sanitation, prompt-injection inspection, response hardening, and ISA
logging remain active. Trust is not a blanket WAF bypass.

## D-04: Optional Policy Fails Closed
- The DG name is held in a variable to avoid BIG-IP link-time validation. `RULE_INIT` checks availability once. If the DG is missing, SwagWAF logs the condition and applies normal rate limiting to every source.

## D-05: Metadata Is Audit Evidence
- The matched DG record and sanitized record value are included in every `SWAGWAF|TRUSTED_SOURCE` event. User-controlled metadata may not inject pipe delimiters, quotes, or newlines into structured logs.

## D-06: Block Lifetime Must Not Be Client-Renewable
- `table lookup -notouch` is required for `block:<ip>` checks. A normal lookup touches the entry and can perpetually renew its idle timeout when a monitor retries continuously.

## D-07: Desired State Precedes Mutation
The future self-service workflow may accept intake from a form or Google Sheet, but the approved desired state must live in Git or an authoritative ServiceNow table. Deployment should reconcile the complete canonical DG. Incremental tmsh record mutations remain a break-glass or implementation detail, not the authoritative state model.

## D-08: Repository-Local Handoff Without AGENTS.md
- SwagWAF uses `.HANDOFF/` as its self-contained context boundary and intentionally does not add a repo-local `AGENTS.md`. Workspace-level safety and file conventions are inherited where available; project decisions and state remain portable in this repo.

## D-09: v0.4.x Accepted Design Scope
- Owner accepted shared defaults beneath per-VIP overrides, per-VIP runtime state, temporary shared-egress rate-observe with payload inspection retained,
version-named one-VIP canaries, and short-throttle bot deterrence without honeypot routing. These are design decisions, not implemented capabilities. See [v0.4.x spec Topic-2](SPEC-v0.4.x.md#topic-2-accepted-owner-decisions) for their scope and the separately pending timer, control-path and notification
choices. Existing architectural decisions are not silently superseded; any necessary reversal requires explicit approval and a new decision.

## D-10: Shared Defaults Data-Group Name
- The shared defaults data group is `/Common/dg_swagwaf_defaults`.

## D-11: Shared Defaults Record Format
- The shared defaults data group is an internal string data group with one setting per record: the record name is the setting key and its value is a
scalar. Additional keys, bounds, source-policy representation, and refresh behavior remain pending owner approval.

## D-12: Per-VIP Settings Record Format
- Each `<full VIP path>_DG` is an internal string data group and uses one setting per record, with the setting key as the record name and a scalar value. Source-policy representation remains pending owner approval.

## D-13: Rate-Window Unit
- The canonical configurable rate-window unit is integer milliseconds, preserving the existing 2,000 ms fallback. Response conversion, numeric bounds, and target-device precision remain open.

## D-14: Rate-Timestamp Table Timeout Conversion
- Convert a positive rate window in milliseconds to a table timeout in whole seconds by rounding up. Timestamp-based filtering determines the rate window; the timeout may retain stale entries longer. Bounds, response semantics, and target-device timing validation remain open. This does not decide block expiry.

## D-15: Baseline Numeric Setting Keys
- The shared-defaults and per-VIP settings use the existing source names and fallbacks: `max_requests=100`, `window_ms=2000`, `violation_threshold=5`,
`violation_window_seconds=30`, and `block_seconds=600`. Bounds, violation-state separation, block expiry, and response behavior remain open. Additional
bot-deterrence and source-policy settings are not determined by this decision.

## D-16: Baseline Numeric Setting Minimums
- The five baseline numeric settings require positive integers. Zero and negative values are invalid, not disable switches. Maximum bounds and the exact response to invalid policy remain pending owner approval.

## D-17: Defer Maximum Request Ceiling
- The `max_requests` upper bound is deferred until authorized traffic and performance measurements. Do not treat a speculative ceiling as approved.

## D-18: Shared-Egress Injection Escalation
- For an explicitly designated, temporary shared-egress exception on a VIP, retain payload inspection and rejection of offending requests. Emit a would-block event instead of creating an injection-triggered source-wide block. Other sources retain normal enforcement. This decision does not identify individual users behind a shared address, establish SIEM receipt, or determine migration of existing blocks.

## D-19: Shared-Egress Exception Expiry
- An expired shared-egress exception stops applying automatically; the source returns to its normal applicable policy. Policy precedence, freshness bounds, and handling of existing blocks remain pending owner approval.

## D-20: Shared-Egress Exception Expiry Format
- Shared-egress exception expiry uses an absolute ISO 8601 UTC timestamp.
- Maximum duration and invalid-timestamp behavior remain pending owner approval.

## D-21: Legacy Shared-State Migration
- The version-named candidate starts with new, empty per-VIP runtime state. 
- It does not copy or delete legacy shared state; old entries remain subject to their existing expiry behavior. 
- A previously blocked source may reach the candidate until it triggers that candidate's controls.

## D-22: Separate Per-VIP Source Exceptions
- Per-VIP settings data groups contain only overrides and inherit other supported settings from shared defaults. 
- Source-specific exceptions use an optional separate per-VIP IP data group containing only exception records.
- Its exact name, record schema, precedence, and refresh behavior remain open.

## D-23: Per-VIP Source-Exception Data-Group Name
- The optional source-exception data group is named `<full VIP path>_sources_DG`. 
- Its record schema, precedence, and refresh behavior remain pending owner approval. 
- This resolves the naming question left open in D-22.

## D-24: Source-Exception Record Format
- Source-exception records use an IP or CIDR key and a semicolon-separated metadata value with explicit `mode`, `owner`, `reason`, and `expires` fields.
The approved initial mode is `rate-observe`; expiry is an absolute ISO 8601 UTC timestamp. 
- Invalid-record handling, additional modes, precedence, and refresh behavior remain pending owner approval.

## D-25: VIP Observe Precedence over Trusted-Source Bypass
- A valid per-VIP `rate-observe` source exception takes precedence over a matching global trusted-source rate bypass on that VIP. This does not decide invalid or expired record behavior beyond the separately approved expiry rule, other source modes, or proxy identity.

## D-26: Invalid Matching Source Exception
- A malformed matching source exception is not applied. 
    - Emit a bounded diagnostic and enforce the normal per-source rate policy on that VIP, even if the source also matches the global trusted-source rate bypass. 
- This may throttle users behind shared egress until the record is corrected.

## D-27: Connection-Local Source-Policy Cache
- Cache the source-policy decision per connection for the VIP and verified peer IP. Check the exception's absolute expiry on every request and do not extend
it past expiry. The cache interval is not yet approved; policy changes can remain stale for that interval. 
- BIG-IP connection and HTTP/2 behavior require device validation.

## D-28: Source-Policy Cache Interval
- The initial connection-local source-policy cache interval is 1,000 ms.
    - Exception expiry is still checked on every request. Load and stress testing are deferred by the owner; 
    - the interval is a starting point, not a measured performance guarantee. 
- This resolves the interval left open in D-27.

## D-29: Shared-Egress Exception Duration
- Each shared-egress exception requires an explicit absolute expiry. 
    - There is no hard maximum duration for now; long-lived records require governance.

## D-30: Invalid-Exception Diagnostic Limit
- Emit at most one malformed-exception diagnostic per VIP and source IP in 60 seconds. 
    - Suppression affects diagnostics only; enforcement still applies to every affected request.

## D-31: Overlapping Source Exceptions
- Only the most-specific matching source-exception record is considered. 
    - If it is expired, use normal applicable policy rather than falling back to a broader exception. 
- Malformed matching records follow D-26.

## D-32: Existing Blocks on Observe Activation
- When a shared-egress observe exception becomes active, honor an existing per-VIP source block until it expires. 
- Do not silently bypass the block merely because the exception was enabled. 
- New escalation follows the approved observe policy after the existing block no longer applies.

## D-33: Optional Sparse VIP Settings
- The owner reaffirmed the direction of an optional per-VIP settings group, created only where overrides are needed. 
- It contains only differences from shared defaults; supported settings absent from it inherit the shared value.
- New shared settings therefore do not require duplicate records for every VIP.
- This confirmation does not approve additional names, keys, or schema details.

## D-34: Forwarded Client Address and Logging
- The owner requested that a forwarded client address be used when present;
    - otherwise use the connection peer, and put the same selected address in the backend header and the log. 
- This is for logging and forwarding, not a change to the peer-based rate-enforcement key. 
- A forwarded address is a claim, not proof of an authenticated user or original client.
- The current local slice handles incoming XFF by selecting its first address,
    - otherwise the peer, and normalizes the existing XFF and X-Custom-XFF aliases.
    - It emits a per-request identity event and records provenance. 
- Invalid XFF falls back to the peer with a diagnostic. 
- Logged XFF-chain and URI values are capped at 256 characters each. 
- These implementation details and their device behavior require review; the per-request event volume is unmeasured. 
- Handling and precedence of other inbound headers, including `True-Client-IP`, remain open. 
-  No result here establishes authentication or authorizes downstream security decisions based on an unverified claim.

## D-35: Target Release Version
- The owner selected v0.4.1 as the target release for the current feature.
- Existing `v0.4.x` filenames and the feature-branch name are unchanged. 
- This does not declare a release, approve deployment, or create a tag.

## Decision-36: Trusted Proxy Client Resolution (supersedes D-34 in part)
- On 261215 the owner confirmed `X-Client-IP` as the configured Cloudflare input, and selected resolved-client enforcement. Membership in the existing configured trusted-proxy DG permits that proxy's configured client-IP input; it does not grant a blanket rate bypass. Do not create a second DG merely because the owner used the shorthand `dg_trusted_proxies`.
- Resolve once per HTTP request; 
    - Reuse the selected client for backend aliases, identity logging, rate counters and resulting violation/block state. 
- Direct or untrusted peers use the connection peer, ignoring caller identity claims.
- Missing, duplicate or invalid required proxy input falls back to the peer with a bounded diagnostic and normal configured rate policy. 
- Preserve other protections and logging. Keep the transport peer separately observable.
- Do not inherit a proxy peer's trusted-source bypass for all resolved clients.
- Peer classification may be cached with defined freshness, but a client identity must not be reused across requests on a proxy connection. 
- Reconcile source-policy matching, payload escalation, resets and state migration with the resolved enforcement identity; changing only the counter key is incomplete.
- Cloudflare ranges are shared and do not authenticate a particular zone:
    - record the actual origin/edge overwrite configuration during authorized validation without treating a claimed header as an authenticated user.
- Required output compatibility includes `X-Forwarded-For`, legacy `X-Forward-For`, and preservation of the existing `X-Custom-XFF` contract.
- Additional aliases need their own format contract. 
- Future admin selection and AVD endpoint discovery are not prerequisites for this implementation.

## Decision-37: Invalid Settings and Inheritance
- The owner selected rejection of affected requests with a bounded diagnostic when configured settings are malformed. 
- Missing groups, keys, or empty values inherit from the next lower layer. Maximum numeric bounds remain undecided.
- The local candidate responds with HTTP 503; device behavior is unverified.

## Decision-38: Settings Refresh and Existing State
- The owner selected `settings_cache_ms` as a positive-integer setting with a 1,000 ms fallback, configurable in shared defaults and overridable per VIP.
Connection-local settings refresh on a subsequent request after the cached interval; an interval change takes effect at that refresh. Existing rate,
violation, and block state is retained across settings changes. Increasing a rate window cannot reconstruct already expired timestamp entries.
Propagation, timing and concurrent HTTP/2 behavior require device verification.

## Decision-39: Trusted-Proxy Configuration Errors
- The owner selected rejection of affected requests with a bounded diagnostic when the configured trusted-proxy group has the wrong type or cannot be read.
    - An absent optional group uses the peer. 
    - The local implementation returns 503;post-change tests and device behavior remain unverified.

## Decision-40: Timers and Reset Scope
- The [owner's 261217 decisions](SESSIONS/261216-acceptance-discovery-gap-analysis/README.md#owner-decisions-261217-for-the-delivery-agent) select fixed block expiry from the initial block, actual remaining seconds for `retry_after` and `Retry-After`, and a violation window fixed from its first violation. Unblock/reset requires an explicit VIP, IP, or VIP+IP scope; all-VIPs operations require an explicit flag and confirmation. IP-only cross-VIP semantics still need a precise contract. Implementation and target behavior remain unverified.

## Decision-41: Release Scope and HA Sync
- The owner deferred the short-throttle feature and numerical performance budget to v0.4.2, while retaining notifications in v0.4.1 and requesting that device timings be recorded without a v0.4.1 budget gate. SwagWAF tools must not trigger config-sync; sync is an operator action through the console or dashboard. The proposed pre-write guard and replaceable state reader, and their outstanding authorization and discovery, are recorded in the [HA assessment](SESSIONS/261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question). Rollout uses blue/green cutover and an isolated-VIP canary with separately authorized rollback.
- The repository root contains a concise `AGENTS.md` for editor-agnostic agent instructions, alongside a human FAQ. `.HANDOFF/` remains authoritative for durable project decisions and process; the root `TRESTLE-BOARD.md` is the project-specific active queue and handoff view. Work follows the owner-approved roles: MAC09 delivers implementation, ADM01 conducts independent QA and design-drift review, and GPT6 independently reviews each candidate version and updates the cheatsheet infographic. DISCOVER, DOCUMENT, DESIGN, and REVIEW sessions are committed locally and held for owner review before push; DIAGNOSE and DELIVER sessions are wrapped and pushed. This supersedes D-08's earlier decision not to maintain a root `AGENTS.md`; that decision is retained as historical context. Subagents, supervised machine-learning work, and MVx experiments remain limited to the specific scope the owner authorizes.

## Decision-42: Cross-VIP Block Preference
- A merge combined two separate historical Decision-42 headings. Project agent instructions and work ownership are retained under Decision-41 above; this heading describes the cross-VIP decision below.
- The owner selected `WARN_ONLY` as the default, with `LOCAL_ONLY` and `GLOBAL` as configurable alternatives in shared defaults and per-VIP overrides. `WARN_ONLY` preserves existing local rate and payload enforcement; `LOCAL_ONLY` limits the configured response to the detecting VIP. `GLOBAL` is triggered only after overlapping blocks are detected and applies to participating VIPs on subsequent requests while honoring their trusted-source and rate-observe exceptions. Log the effective preference and action. This supersedes Decision-2's prohibition on opt-in shared-scope blocking, not the requirement for per-VIP counters or the explicit authorization of administrative reset. 
- A CAPTCHA challenge was discussed but not approved or implemented.

## Decision-43: Bounded Participant Discovery
The owner approved the [bounded discovery proposal](SESSIONS/261222-MAC09-Candidate/README.md#pre-existing-block-reproduction-and-bounded-proposal): a string inventory of at most 32 qualified VIPs, a scan on local block creation and a five-second minimum interval for blocked retries per client/VIP. Invalid, missing, empty or unreadable inventory must not produce a partial participant scan; report incomplete discovery while retaining existing local enforcement and index behavior. The [implementation packet](SESSIONS/261222-MAC09-Bounded-Discovery/README.md) records limits and evidence. This approval does not authorize the separate control bridge, notification integration or production-device operations.

## Decision-44: Standalone Deployment and Dashboard Ownership

On 261228 the owner approved the deployment-script specification and repository separation. SwagWAF owns its standalone CLI, candidate/version and SwagWAF artifact/record mapping. The generic F5 v0.4 library owns transport, discovery, plan/apply/readback, record and attachment preservation, and recovery. The toolkit/dashboard repository owns UI assets and its server-side adapter. The dashboard invokes the same operations; it does not hold device credentials or implement another deployment algorithm.

Standalone means no dashboard or full toolkit installation required. Deliver a pinned minimal library dependency with the CLI through an explicit, reproducible distribution contract; do not depend on an arbitrary sibling checkout or maintain an independently edited copy of the generic engine. Reuse and extend the existing F5 v0.4 object core and credential helpers. The package/module layout and dependency version are delivery tasks, not already implemented or published.

The first standalone transport is credential-aware SSH/SCP/TMSH, with secrets obtained through an approved provider into memory, verified host identity, bounded execution and no password-bearing arguments, files or logs. This updates the earlier session's direct-iControl-first sequencing for the standalone path; it does not duplicate the core or prohibit a later REST adapter. The CLI exposes discover, plan, apply, verify and restore operations through the same callable contract the future backend will consume. Device transport and credential acquisition remain separate from plan construction.

Every mutation requires an exact approved target/VIP/artifact scope, candidate hash/revision, fresh readback, consumer/HA guard, protected original state or confirmed absence, reviewed diff and explicit apply approval. Preserve unrelated DG records and attachment ordering. Updating an existing shared group or same-name rule can affect all consumers; block an unapproved shared-consumer change rather than silently treating it as a canary-only operation. Prefer a version-named candidate and deliberate replacement of the selected enforcement slot, never double enforcement. No automatic config-sync, broad runtime reset or retry after an ambiguous write.

The owner reports one canary VIP with one attached rule and accepts preservation/readback to exercise recovery. This does not establish object absence; prior cache showed older source and a marker record. Authoritative readback resolves that discrepancy. Confirmed-new objects require an absence record and removal-based rollback; existing objects require protected recovery data. QA and later multi-rule clusters using shared DGs require explicit consumer-aware plans and preservation of their older behavior.

Move only dashboard-specific files and corresponding handoff evidence to the selected dashboard/toolkit repository in its own delivery session. Do not transplant the sandbox branch's SwagWAF QA/test history, delete the original assets before a verified destination exists, or create a long-lived untracked second source. The final UI destination and its assigned working branch must be confirmed before relocation.

The next feature round starts from the current design wrap, which already includes strengthened canary tests and the sandbox. No merge of all historical branches into dev is a prerequisite. First deliver/test the standalone contract offline, then obtain the complete live-change/traffic scope and exercise canary deployment, marker, five observer-backed cases and recovery. A full regression must retain the existing Windows snapshot failure until properly fixed; five skips and simulated checks are not device acceptance. Existing v0.4.1 control, notification and release gates remain open. This decision authorizes design and local implementation preparation, not live credentials, appliance changes, Git publication or release.
