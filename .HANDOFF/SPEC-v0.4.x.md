# Spec: SwagWAF v0.4.1 policy, identity and operational control

```
# --------------------------------------------------------------------------
# NOTES: .HANDOFF/SPEC-v0.4.x.md
# --------------------------------------------------------------------------
# ABSTRACT: Public-safe design checkpoint; accepted choices and pending criteria.
# CREATED: 261213 BY: Joe Negron - LogicWizards
# UPDATED: 261215 BY: Joe Negron - LogicWizards
# UPDATED: 261216 BY: Joe Negron - LogicWizards
# UPDATED: 261218 BY: Joe Negron - LogicWizards
# UPDATED: 261218 BY: Joe Negron - LogicWizards - timer contract clarification
# UPDATED: 261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - discovery contract
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# VERSION: 0.4.0.2
# TARGET: SwagWAF v0.4.1 (draft)
# STAGE: DESIGN-REVIEW
# --------------------------------------------------------------------------
```

## Topic-1: Status and boundaries

This is not a completed or validated v0.4.1 release. Offline development started from source baseline 961442e, whose header was v0.3.8.1. An authorized QA compile preflight is recorded separately; it is not deployment or acceptance. Existing source defaults are hardcoded in RULE_INIT. Deployment-specific tuning must not silently become a new product default.

Intent: per-VIP tuning, shared-egress policy, verified client identity, backend header aliases and safe operations on SwagWAF-owned state.

Public examples must use synthetic addresses. Customer DG records, collector exports, credentials, hostnames and deployment details stay outside Git.

Out of scope: dashboard integration, new identity platforms, automatic trust of discovered management subnets, unrelated debt and lite-rule convergence. No blanket bypass of TLS, payload inspection or response hardening. No generic purge of LTM session or persistence state.

## Topic-2: Accepted owner decisions

| Decision | Accepted scope |
|---|---|
| Decision-1 (settings layers) | Hardcoded fallback -> shared defaults DG -> full VIP path plus `_DG` overrides |
| Decision-1a (shared defaults name) | `/Common/dg_swagwaf_defaults` |
| Decision-1b (shared defaults format) | Internal string DG; one setting per record, with a setting key and scalar value |
| Decision-1c (per-VIP settings format) | Internal string `<full VIP path>_DG`; one setting per record, with a setting key and scalar value |
| Decision-1h (optional sparse overrides) | A VIP settings group is needed only for overrides; missing supported settings inherit shared defaults |
| Decision-1d (rate-window unit) | Integer milliseconds; existing fallback remains 2,000 ms |
| Decision-1e (rate-timestamp timeout) | Convert a positive millisecond window to whole seconds by rounding up |
| Decision-1f (baseline numeric keys) | `max_requests=100`, `window_ms=2000`, `violation_threshold=5`, `violation_window_seconds=30`, `block_seconds=600` |
| Decision-1g (baseline numeric minimums) | Each of the five settings must be a positive integer; zero and negatives are invalid |
| Decision-1i (invalid settings) | Reject affected requests and emit a bounded diagnostic; missing or empty values inherit |
| Decision-1j (settings refresh) | `settings_cache_ms` is positive, defaults to 1,000 ms, and can be overridden in shared or VIP settings; retain existing rate, violation and block state |
| Decision-1k (proxy group errors) | Reject affected requests with a bounded diagnostic when the trusted-proxy group has the wrong type or cannot be read; an absent optional group uses the peer |
| Decision-2 (state isolation) | Counters, violations and ordinary blocks isolated per VIP; shared-scope blocking opt-in superseded in part by Decision-42 |
| Decision-2a (legacy-state migration) | Start with empty per-VIP state; do not copy or delete legacy shared state |
| Decision-3 (shared egress) | Temporary per-VIP rate-observe for identified shared egress; retain payload inspection and request rejection |
| Decision-3a (shared-egress injection escalation) | Reject offending requests and emit would-block events rather than creating injection-triggered source-wide blocks for the exception |
| Decision-3b (shared-egress expiry) | Expired exceptions stop applying automatically; normal applicable policy resumes |
| Decision-3c (shared-egress expiry format) | Absolute ISO 8601 UTC timestamp |
| Decision-3d (source-exception storage) | Optional separate per-VIP IP DG; per-VIP settings remain sparse overrides |
| Decision-3e (source-exception DG name) | `<full VIP path>_sources_DG` |
| Decision-3f (source-exception record) | IP/CIDR key; semicolon-separated `mode`, `owner`, `reason`, and `expires` metadata |
| Decision-3g (VIP observe precedence) | A valid per-VIP rate-observe exception overrides the matching global trusted-source bypass on that VIP |
| Decision-3h (invalid source exception) | Emit a bounded diagnostic and enforce per-source rate policy, even when the global trusted-source bypass matches |
| Decision-3i (source-policy refresh) | Connection-local VIP/peer cache; check absolute exception expiry on every request |
| Decision-3j (source-policy cache interval) | Initial maximum age 1,000 ms |
| Decision-3k (exception duration) | Explicit expiry required; no hard maximum for now |
| Decision-3l (invalid-exception diagnostics) | At most one diagnostic per VIP/source per 60 seconds; enforce every affected request |
| Decision-3m (overlapping exceptions) | Consider only the most-specific match; expiry falls back to normal applicable policy |
| Decision-3n (existing block on observe activation) | Honor an existing per-VIP source block until it expires |
| Decision-3o (client address for logging and forwarding) | Superseded in part by Decision-36 and Topic-3: direct requests use the peer; trusted proxy input resolves the client for forwarding, logs and enforcement. Cloudflare input is `X-Client-IP`. |
| Decision-5 (rollout) | Blue/green cutover and isolated-VIP canary, with version-named candidate and explicit rollback; stable source filename |
| Decision-6 (bot deterrence) | Configurable short throttling is deferred to v0.4.2; no honeypot routing or blocking waits in TMM |

The [owner's 261217 decisions](SESSIONS/261216-acceptance-discovery-gap-analysis/README.md#owner-decisions-261217-for-the-delivery-agent) select fixed block expiry, actual remaining retry time, a fixed violation window and explicit reset scopes. See [Decision-40](DESIGN.md#decision-40-timers-and-reset-scope) for the recorded boundaries. These decisions are not evidence of implementation.

### Settings and source policy

- Additional setting keys and numeric maximums remain open.
- Per-VIP settings records contain only overrides; missing supported settings inherit. Source exceptions use the optional per-VIP IP DG named `<full VIP path>_sources_DG`. Records have IP/CIDR keys and semicolon-separated `mode`, `owner`, `reason`, and `expires` metadata; the initial mode is `rate-observe`. Additional modes and other precedence rules remain open.
- A malformed matching source exception is not applied: emit a bounded diagnostic and enforce per-source rate policy on that VIP, even for a source also matching the global trusted-source bypass. Emit at most one such diagnostic per VIP/source per 60 seconds; enforce every request.
- Source-policy decisions use a connection-local VIP/selected-client cache. Exception expiry is checked on every request. The initial maximum cache age is 1,000 ms; configuration changes may remain stale for that duration after the device applies them.
- The `max_requests` upper bound is deferred pending authorized traffic and performance measurements; no speculative ceiling is approved.
- Rate-window response conversion remains open; sub-second precision and table timing require target-device validation.
- Missing groups, keys and empty values inherit. Malformed configured settings reject affected requests with a bounded diagnostic. Settings refresh on a subsequent request after the previously cached interval; existing state is retained. Expired rate entries cannot be reconstructed if a window increases.
- No runtime writes to shared static defaults.
- Use only the most-specific matching source exception; an expired match falls back to normal applicable policy, not a broader exception. Reject conflicting records before mutation.
- Proposed modes: enforce, rate-observe, rate-bypass and explicit deny. Deny must outrank bypass. Full schema/precedence still requires approval.
- Greylist is a temporary rate policy, not trusted/allow-all. Require owner, reason and expiry. Shared-egress expiry is an absolute ISO 8601 UTC timestamp with no hard maximum duration for now. Expired exceptions stop applying automatically; other policy precedence rules remain open.
- Known shared egress starts rate-observe, logging would-throttle/would-block; others retain normal enforcement. Measure before choosing higher enforced limits.
- When observe mode becomes active, an existing per-VIP source block remains effective until it expires; subsequent escalation follows observe policy.
- Admins may change policy based on existing SIEM alerts. Automatic changes need a separately approved authenticated integration.
- For designated shared egress, payload-triggered source-wide blocks are observed rather than created; offending requests are still rejected. If rate/injection escalation differs, their violation state must be separate.
- Per-VIP state does not distinguish users behind one aVDI/NAT source within a VIP.
- The candidate starts with empty per-VIP state without copying or deleting old shared state. Previously blocked sources may reach the candidate until its controls block them; legacy entries retain their existing expiry behavior.

### Timer diagnosis and owner decision

The prior source used client-IP-only keys, not one timer for every user of a VIP. Violation increments renew idle observation time. Block lookup already uses `-notouch`; normal blocked retries therefore do not renew that entry. Block creation uses `table set` without explicit absolute lifetime, and subsequent creation paths can replace the entry. The prior source used request timestamps as table keys with a constant value, so same-millisecond requests could overwrite an entry and be undercounted. The candidate increments a count per timestamp; a local reproducer passes, but target-device semantics and performance remain unverified. The separate count-then-increment sequence is not an atomic threshold check.

Owner direction: block expiry is fixed from the initial block; later traffic cannot extend it. `retry_after` and `Retry-After` report actual remaining seconds. The violation window is fixed from the first violation, with the existing 30-second default. Test concurrent and already-collected requests. Admin unblock/extension remains a distinct audited operation. Short-throttle behavior is deferred to v0.4.2.

## Topic-3: Client identity and backend headers

- **261215 owner clarification, superseding earlier forwarded-XFF direction:** for direct traffic, preserve the established backend behavior using the connection peer, rather than accepting a caller's XFF as the selected address. The owner confirmed with Cloud and AppSec that the Cloudflare path supplies `X-Client-IP`; use its validated value only for the approved proxy path. Missing, duplicate or invalid required proxy input falls back to the peer with a bounded diagnostic and normal configured rate policy. The owner reports conditional pilot approval; this is not implementation, acceptance, or authorization for device changes.
- Preserve the selected address consistently in the applicable backend headers and identity log fields while keeping transport peer and claimed address distinguishable. Confirm the baseline backend behavior after all rules and profiles. The owner needs both `X-Forwarded-For` and legacy `X-Forward-For` compatibility; inventory any other required aliases and their formats before implementation. The inspected rule already writes `X-Custom-XFF`; do not assume all header names have interchangeable syntax.
- **261215 enforcement decision:** membership in the configured trusted-proxy DG permits use of that proxy's configured client-address input. Resolve once per HTTP request and reuse the selected client for forwarding, identity logs, rate counters and resulting violation/block state. For the Cloudflare path, that input is `X-Client-IP`. Direct or untrusted peers use the transport peer and normal configured throttling; caller headers do not grant trust. Proxy membership is not a rate bypass: do not inherit an exemption for all clients merely because their proxy peer also matches a trusted-source subnet. Preserve logging and other protections. Validate the related source-policy, payload escalation and reset paths against the same enforcement identity; do not change only the rate-counter key. Peer trust may be cached with defined freshness, but never reuse a previous request's forwarded client identity.
- The existing `src=IP:port` format and full output-alias contract remain open. Future admin-tool header selection is an idea, not a committed v0.4.1 deliverable.
- Test direct spoofing, trusted-path valid/missing/duplicate/malformed input, IPv4/IPv6, output aliases, peer fallback, enforcement behavior, and correlated BIG-IP, backend and SIEM values. Verify trust and edge overwrite; Cloudflare IP ranges alone do not authenticate a particular zone.
- The candidate at `4683fb2` does not implement this confirmed Cloudflare input. Its first-XFF behavior is not this direct-traffic contract.

- Separate transport peer, effective client and identity provenance.
- Cloudflare path: an authenticated identity requires an approved origin trust contract; shared Cloudflare IP ranges alone do not identify the owner's zone. Confirm the injected header, Workers, Pseudo IPv4 and intermediaries. Do not silently substitute `True-Client-IP`.
- Do not treat the leftmost XFF entry as authenticated. Trusted XFF identity requires an approved proxy-chain contract.
- Validate IPv4/IPv6, duplicates, malformed/missing headers and chain bounds. Reject/fallback behavior must be explicit; fallback must not accidentally treat all users as one trusted proxy identity.
- Received chains are bounded diagnostic evidence, not authentication. Proxy trust is separate from rate-policy exemption.
- Configure one or multiple output aliases per VIP/application. Remove inbound copies and write authoritative values. XFF defaults to a validated single IP; chain output needs an explicit contract. X-Real-IP/custom aliases carry a single IP; Forwarded has its own syntax, including IPv6 quoting. Prohibit header injection.
- Exact legacy aliases and source-specific mapping are unresolved.

## Topic-4: Operational control

Explicit action and F5 target, with an explicit VIP, IP, or VIP+IP scope for unblock/reset. Any all-VIPs action requires an explicit flag and confirmation. Distinguish VIP IP from client IP and reject ambiguous IP/port/partition selectors; IP-only cross-VIP semantics need a precise contract.

The owner's [Decision-42](DESIGN.md#decision-42-cross-vip-block-preference) selects `cross_vip_action` in the shared settings group and optional VIP override: `WARN_ONLY` (fallback; keep existing local enforcement), `LOCAL_ONLY` (local enforcement) or `GLOBAL` (block across participating VIPs after detecting overlapping blocks). Log the effective preference and action to `local0`. The detecting VIP's preference controls whether a global block is created; an active global block applies to subsequent requests on participating VIPs regardless of their preference, but trusted-source and rate-observe exceptions are honored there. A global block uses the detecting VIP's remaining fixed block interval and is not renewed by retries. [Decision-43](DESIGN.md#decision-43-bounded-participant-discovery) adds bounded discovery of configured participants' pre-existing blocks; missing or invalid inventory is incomplete, and omitted VIPs remain undiscoverable by that scan. The index is not a complete cross-VIP inventory or reset selector. Device correctness, concurrency, mirroring and log delivery remain unverified. This does not authorize or implement cross-VIP reset.

Proposed actions: inspect, unblock-client, reset-vip, reset-swagwaf, upsert/remove-source-policy, snapshot-dg and copy-dg.

- Specify clearing blocks, violations and rate counters independently. Omitting selectors must not cause a broad reset.
- Reset only SwagWAF-owned state; never other LTM state or policy DGs. Broad actions need scope preview and explicit confirmation.
- REST preferred, tmsh fallback where supported. No stock arbitrary-table REST endpoint has been established; tmsh is not a generic iRule table shell.
- Select a secure runtime bridge before implementing mutation. Do not expose an unauthenticated control endpoint on application VIPs. Define authorization, replay defense, audit/results, rate limits and failure behavior.
- Never retry via another transport after an ambiguous mutation timeout.
- Namespaced state plus bounded indexing or generation reset must support scope selection without funneling all traffic onto one TMM. Define cleanup, concurrency, existing-connection freshness, HA and actual mirroring behavior.
- DG changes: validate, preview, snapshot destination, approve, apply, read back, compare and report HA sync. The owner directed a pre-write guard that refuses standby or out-of-sync state, with an explicit pending-state override, and a replaceable state reader. Its exact behavior and freshness require design and tests. After a write, print the sync command for the operator; SwagWAF tools never trigger config-sync. Sync happens through the console or dashboard. See the [owner's HA direction](SESSIONS/261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question). Invalid input leaves the destination unchanged. Credentials remain outside logs and arguments.

### SMTP notification proposal

Optional configured notification is requested; architecture is not approved. Keep structured syslog primary. Emission does not prove SIEM delivery/alerting. Use an approved out-of-band notifier/relay, not SMTP inside HTTP/TMM processing. Explicit modes may select SIEM-only, SMTP or both; do not infer failure from silence. Keep recipients/credentials in local configuration; minimize event content, deduplicate/rate-limit, bound retries and report delivery failures explicitly. Disabled SMTP leaves existing behavior unchanged.

## Topic-5: Acceptance criteria

These are required behavior tests after approval, not claims of current success. Tests must reproduce old defects before implementing the related fixes.

| ID | Required outcome |
|---|---|
| AC-01 | No optional policy preserves approved baseline responses/events without implicit default changes; state changes follow the explicit migration contract |
| AC-02 | Inheritance, partial overrides, missing/deleted DGs, invalid values and diagnostics behave as specified |
| AC-03 | Same client on two VIPs has isolated counters/violations/blocks; migration tested |
| AC-04 | Source modes and host/CIDR precedence work; deny outranks bypass; other controls remain active |
| AC-05 | Shared-egress aggregate behavior and approved injection escalation are tested |
| AC-06 | Direct spoofing fails; authenticated proxy identity, IPv6, duplicate/missing/malformed headers and multi-hop cases pass |
| AC-07 | Output aliases agree; inbound duplicates replaced; Forwarded formatting and injection rejection pass |
| AC-08 | Selected-client/VIP unblock clears only requested state; control clients/VIPs remain unchanged |
| AC-09 | Scoped/broad SwagWAF resets preserve unrelated state and DGs; omission, ambiguity, concurrency and repeated commands tested |
| AC-10 | Unauthorized, replayed or invalid control operations cannot mutate state; results/audits expose actual outcomes |
| AC-11 | DG preview/snapshot/copy/readback/idempotency and failure paths preserve destination; fallback cannot duplicate mutation |
| AC-12 | Approved freshness bound holds for policy edits/resets on new and existing connections |
| AC-13 | Events expose peer, effective client, provenance, VIP, policy, mode and action without breaking existing parsers or leaking/injecting fields |
| AC-14 | Selected source compiles on target BIG-IP; expiry, HA, mirroring and rollback verified |
| AC-15 | Deferred to v0.4.2: measured latency/throughput/TMM impact meets owner-approved numerical budget. Record device timings as evidence without a v0.4.1 pass/fail budget. |
| AC-16 | PyST discovers/runs the complete required suite with zero failures/errors; required integration tests execute, not skip |
| AC-17 | Approved infographic/runbook depicts implemented behavior using synthetic examples |
| AC-18 | Block expiry is fixed from initial creation; every 429 reports the remaining retry interval in JSON `retry_after` and the `Retry-After` header; the violation window is fixed from the first violation; repeated/concurrent behavior is verified and control scopes remain unaffected |
| AC-19 | Configured notifications, deduplication, disabled SMTP, relay failures and retry limits pass |
| AC-20 | Version-named dark launch/canaries do not double-enforce or change control VIPs; deployment identity and rollback verified |
| AC-21 | Deferred to v0.4.2: bot-deterrence short throttle/recovery honors shared-source exceptions; no blocking waits or honeypot routing |

Offline Tcl stubs cannot prove BIG-IP event semantics. HTTP status alone cannot prove backend headers or SIEM receipt.

## Topic-6: Delivery gates and open choices

TDD: red -> green -> refactor. PyST is the required runner, not pytest alone. Use the current [ipscan PyST](https://github.com/wwwizards/ipscan/blob/main/pyst.py); verify its actual CLI on the implementation host. Standalone recovery and PSST feature parity are not prerequisites.

Done requires accepted scope, complete PyST test discovery/results, executed required integration tests, exact source/deployment identity, QA compile, rollback, recorded device timings, resolved review findings and persistent handoff. The numerical performance budget and short throttle are deferred to v0.4.2; notifications remain in v0.4.1. No hidden skips/xfails; unavailable device tests mean BLOCKED, not DONE. After any fix, rerun affected tests and the final complete suite.

Dark launch must not double-block/count or mutate legacy headers/state. Safe co-attachment is not assumed: prefer replay if coexistence is unproven. Promote the same tested source to one QA then one PROD VIP after approvals. Keep legacy attachment for rollback and control VIPs unchanged. No shared-policy edits that affect legacy consumers. Dates are targets, not validated promises. No silent release split to evade accepted criteria.

Before implementation, resolve:

1. Additional DG setting keys and remaining schema, thresholds and maximum bounds.
2. Source-policy precedence beyond the approved VIP observe and overlap cases.
3. Verify the locally implemented fixed block and violation windows and remaining retry time on an authorized target; resolve the cross-VIP pre-existing-block discovery gap. Short-throttle behavior is deferred.
4. Authenticated proxy topology, malformed-input policy and output aliases.
5. Secure runtime bridge, reset semantics and SMTP architecture/trigger.
6. Exact QA scope/window; the numerical performance budget is deferred.
7. Final infographic selection and full-suite PyST command.

## Topic-7: References

- [F5 table semantics](https://clouddocs.f5.com/api/irules/table.html)
- [Cloudflare header/trust rules](https://developers.cloudflare.com/fundamentals/reference/http-headers/)
- [Current source](../src/iRule-SwagWAF.tcl)
- [Local handoff protocol](PROTOCOL.md)
- [Process lessons](LIGHTBULB-LOG.md)
- [Discovery handoff](SESSIONS/261213-v04-discovery/README.md)
