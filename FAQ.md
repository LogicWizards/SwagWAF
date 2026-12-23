# SwagWAF FAQ

```
# --------------------------------------------------------------------------
# NOTES:  FAQ.md
# --------------------------------------------------------------------------
# ABSTRACT: Operational answers for SwagWAF versions, data groups, trusted
#     sources, rate-limit state, BIG-IP compatibility, logging, and rollout.
# CREATED:  260730 BY: JN
# UPDATED:  260731 BY: Sol(GPT5.6)::Copilot:MAC-00
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

<!-- @import "docs/swagwaf-preview.css" -->

## What can I configure in the v0.4.1 candidate?

This is a **development inventory**, not a release or deployment guide. The candidate is uncommitted, not code-complete, and not verified on BIG-IP. See the [acceptance matrix](.HANDOFF/ACCEPTANCE-v0.4.x.md) for evidence.

- **✅** means the stated mechanism exists in the candidate; it does not mean all acceptance tests or device validation passed.
- **25%** is a rough planning estimate: direction accepted, implementation still missing. **50%** means a meaningful subset exists but the stated scope remains incomplete. **0%** means no implementation identified. These estimates are not measurements, delivery dates or approval.
- **DG** means data group; **VIP** means virtual server. The first six settings use hardcoded fallback → shared defaults DG → optional sparse VIP DG. Other entries say explicitly how they are changed.
- Version is the earliest documented release or development checkpoint containing the feature, not necessarily the first commit that introduced the exact variable. `≤0.3.8` is a verified upper bound, not a claim that the option first appeared in v0.3.8; `unknown` is not a guess. `v0.4 draft` refers to this unreleased candidate.
- Vendor notes show **similar mechanisms**, not equal defaults, algorithms or interchangeable security. **🤔** means not yet verified; **❌** means a specifically documented absence or non-applicability, with the reason stated. A ❌ for the two-second default does not mean the vendor lacks rate limiting. Plans, licenses and propagation differ. Links in the table identify the supporting documentation.
- **Azure** below means Application Gateway WAF v2 unless Front Door is named. **F5 ASM** means licensed BIG-IP ASM/Advanced WAF; **F5 XC** means F5 Distributed Cloud, a separate product. Related controls marked in words are not claims of feature parity.

| Status | Variable / setting | Added | Description, current default and configuration | Cloudflare | AWS WAF | Azure WAF | F5 ASM / BIG-IP WAF | F5 XC |
|---|---|---|---|---|---|---|---|---|
| ✅ | `max_requests` | ≤v0.3.8; DG v0.4 draft | Requests per window; fallback **100**; shared/VIP DG. Maximum undecided. | [Requests per period][faq-cf-rate] | [Rate limit][faq-aws-rate] | [Threshold][faq-az-rate] | [Login-failure threshold][faq-f5-policy], not general request rate | [DDoS RPS threshold][faq-f5-xc-ddos], different trigger |
| ✅ | `window_ms` | ≤v0.3.8; DG v0.4 draft | Rate window; fallback **2,000 ms**; shared/VIP DG. | ❌ [2 s unavailable][faq-cf-availability]; supported periods start at 10 s | ❌ [2 s unavailable][faq-aws-rate]; 60/120/300/600 s | [Sliding window][faq-az-rate]; exact 2 s availability 🤔 | [Login-detection period][faq-f5-policy]; general rate equivalent 🤔 | 🤔 |
| ✅ | `violation_threshold` | ≤v0.3.8; DG v0.4 draft | Block after **5** violation points; rate and payload contribute. | 🤔 | 🤔 | 🤔 | [Login-failure threshold][faq-f5-policy]; combined points 🤔 | [Risk-score actions][faq-f5-xc-waf]; combined points 🤔 |
| ✅ | `violation_window_seconds` | v0.3.8.1 dev; DG v0.4 draft | Violation idle timeout, **30 s**; fixed vs renewable open. | 🤔 | 🤔 | 🤔 | [Brute-force measurement period][faq-f5-policy]; point window 🤔 | 🤔 |
| ✅ | `block_seconds` | ≤v0.3.8; DG v0.4 draft | Block idle timeout, **600 s**; expiry semantics open. | [Mitigation duration][faq-cf-rate] | [Action while over rate][faq-aws-enforce] | [Window-based action][faq-az-rate] | [Brute-force prevention duration][faq-f5-policy]; general timer 🤔 | [DDoS ACL: 20 min][faq-f5-xc-ddos]; different trigger |
| ✅ | `settings_cache_ms` | v0.4 draft | Settings refresh age **1,000 ms**; subsequent requests; prior state retained. | 🤔 | [Propagation seconds–minutes][faq-aws-response]; not a cache setting | 🤔 | 🤔 | 🤔 |
| ✅ | `/Common/dg_swagwaf_defaults` | v0.4 draft | Optional shared string DG; missing/empty keys inherit fallback. | 🤔 | 🤔 | [Gateway policy][faq-az-policy]; field inheritance 🤔 | 🤔 | [LB WAF inherited by routes][faq-f5-xc-lb]; field inheritance 🤔 |
| ✅ | `<full VIP path>_DG` | v0.4 draft | Sparse per-VIP setting overrides; other values inherit. | 🤔 | 🤔 | [Listener policy][faq-az-policy]; field inheritance 🤔 | 🤔 | [Per-route WAF][faq-f5-xc-lb]; field inheritance 🤔 |
| ✅ | `trusted_sources_dg` | v0.3.8 | Source-named IP/CIDR group bypasses rate only; other protections remain. | [Targeted Skip][faq-cf-skip] | [Allow/Count][faq-aws-actions]; different termination | 🤔 | 🤔 | [Source rules and WAF controls][faq-f5-xc-service]; rate-only bypass 🤔 |
| ✅ | `trusted_proxies_dg` / `X-Client-IP` | v0.3.8.1 dev; enforcement v0.4 draft | Only DG-listed peers may supply one valid client header; invalid/missing uses peer. IP ranges alone do not authenticate a zone. | 🤔 | [Configurable forwarded-IP header][faq-aws-forwarded]; different fallback | [XFF grouping][faq-az-rate]; peer trust 🤔 | 🤔 | [Header precedence and XFF hops][faq-f5-xc-lb]; peer authentication 🤔 |
| ✅ | `mode=rate-observe` | v0.4 draft | Per-VIP `<full VIP path>_sources_DG` exception observes rate, still rejects payload; existing block retained. | [Log action][faq-cf-rate]; plan-dependent | [Count][faq-aws-enforce] continues evaluation | [Policy detection mode][faq-az-policy]; not source-specific equivalent | [Alarm/block settings][faq-f5-policy]; source-specific rate observe 🤔 | [Rule observation mode][faq-f5-xc-service]; rate-specific behavior 🤔 |
| ✅ | `owner`, `reason`, `expires` | v0.4 draft | Required source-exception metadata; expiry is absolute UTC. | 🤔 | 🤔 | 🤔 | 🤔 | [Rule name/description][faq-f5-xc-service]; expiry contract 🤔 |
| ✅ | `dg_name` / pattern records | v0.3.0; name v0.3.2 | String DG holds literal phrases with HIGH/MEDIUM/LOW levels. | 🤔 | 🤔 | 🤔 | [Violation alarm/block][faq-f5-policy]; phrase tiers 🤔 | [Signature accuracy actions][faq-f5-xc-waf]; phrase tiers 🤔 |
| ✅ | `injection_patterns` | ≤v0.3.8 | Source-edited fallback patterns if DG unavailable; not per VIP. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |
| ✅ | `debug` | v0.3.1 | Source setting, default **0**; enables TRACE logging. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |
| 50% | Numeric setting validation / maximums | v0.4 draft | Positive integers required; safe upper limits and further keys open. | [Period bounds vary by plan][faq-cf-availability] | [Min 10 requests; fixed windows][faq-aws-rate] | 🤔 | [Login threshold limits][faq-f5-policy]; not general rate | 🤔 |
| 50% | Source modes and precedence | v0.4 draft | Observe and trusted bypass exist; deny and full precedence incomplete. | [Block/Skip/Log][faq-cf-actions] | [Allow/Block/Count][faq-aws-actions] | 🤔 | [Alarm/block][faq-f5-policy]; exact precedence 🤔 | [Ordered Allow/Deny/Next][faq-f5-xc-service]; exact parity 🤔 |
| 50% | Outbound client-header aliases | v0.4 draft | Three aliases written; arbitrary selection and `Forwarded` remain open. | [Transforms][faq-cf-headers]; restrictions apply | [Custom headers][faq-aws-response]; selected actions | 🤔 | 🤔 | [Request header manipulation][faq-f5-xc-lb]; exact aliases 🤔 |
| 50% | Rate response / `retry_after` | v0.3.8.1 dev | Configured seconds reported, not actual remaining time; customization open. | [Custom block response][faq-cf-rate]; remaining time 🤔 | [Custom block response][faq-aws-response]; remaining time 🤔 | 🤔 | 🤔 | [Direct route response][faq-f5-xc-lb]; rate response 🤔 |
| 25% | Short-throttle threshold, duration, response, recovery | v0.4 draft | Deterrence required; values and behavior not implemented or decided. | [Throttle][faq-cf-rate]; plan/action limits | [Over-limit actions][faq-aws-enforce] | [Window throttling][faq-az-rate] | 🤔 | [DDoS mitigations][faq-f5-xc-ddos]; not equivalent |
| 0% | Fixed vs renewable block expiry | v0.4 proposed | Existing creation can replace a block; fixed expiry not approved. Ordinary lookups use `-notouch`. | [Mitigation duration][faq-cf-rate]; renewal 🤔 | [Over-rate action][faq-aws-enforce]; different mechanism | [Window-based][faq-az-rate]; different mechanism | 🤔 | [DDoS ACL: 20 min][faq-f5-xc-ddos]; renewal 🤔 |
| 0% | Fixed vs renewable violation window | v0.4 proposed | Existing violation timeout renews on increments; change undecided. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |
| 25% | Scoped unblock / reset selectors | v0.4 draft | Secure bridge, selectors and clearing semantics undecided and unimplemented. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |
| 25% | Safe DG preview / snapshot / apply / readback | v0.4 draft | Workflow required; existing updater lacks safe preview/backup and disables TLS verification. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |
| 0% | Notification mode / relay / retries | v0.4 proposed | SMTP and delivery policy require approval; no mail in request path. | 🤔 | 🤔 | 🤔 | 🤔 | 🤔 |

`window_seconds` is a derived request-window timeout in the current request path, not a seventh independent DG setting. The `*_ready` variables are runtime detection results, not operator settings. The source-exception cache age (**1,000 ms**) and diagnostic suppression (**60 s**) are currently hard-coded, not supported DG keys. TLS versions, payload collection limit, violation-point weights and response hardening are also source behavior, not user-configurable DG settings in this candidate. Changing source is not the same as an approved per-VIP policy option.

**Vendor references:** [Cloudflare rate parameters][faq-cf-rate] document plan-dependent request periods, actions and mitigation durations. [AWS rate settings][faq-aws-rate] document permitted windows and limits, not a SwagWAF-style violation counter. [Azure Application Gateway rate limiting][faq-az-rate] describes listener-separated counters and approximate window enforcement; [Front Door][faq-az-frontdoor] is a different product with separate edge counters. [F5 BIG-IP WAF policy schema][faq-f5-policy] supports configurable violation behavior, but the reviewed page does not establish a direct match for each timer above. F5 XC's DDoS controls, service policies, route controls and application firewall are related but separate mechanisms; the table identifies the relevant one. No ❌ is used where absence of the specifically named capability was not established.

The [comparison stylesheet](docs/swagwaf-preview.css) adds responsive widths, alignment and banding. Markdown Preview Enhanced imports it through the hidden comment above; for VS Code's built-in preview with SwagWAF as the workspace root, add `"markdown.styles": ["docs/swagwaf-preview.css"]` to workspace settings. GitHub renders the Markdown table without that stylesheet.

[faq-cf-rate]: https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/
[faq-cf-availability]: https://developers.cloudflare.com/waf/rate-limiting-rules/#availability
[faq-cf-skip]: https://developers.cloudflare.com/waf/custom-rules/skip/
[faq-cf-actions]: https://developers.cloudflare.com/ruleset-engine/rules-language/actions/
[faq-cf-headers]: https://developers.cloudflare.com/rules/transform/request-header-modification/
[faq-aws-rate]: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-high-level-settings.html
[faq-aws-enforce]: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-request-limiting.html
[faq-aws-actions]: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-action.html
[faq-aws-forwarded]: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-forwarded-ip-address.html
[faq-aws-response]: https://docs.aws.amazon.com/waf/latest/developerguide/waf-custom-request-response.html
[faq-az-rate]: https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/rate-limiting-overview
[faq-az-policy]: https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/create-waf-policy-ag
[faq-az-frontdoor]: https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/waf-front-door-rate-limit
[faq-f5-policy]: https://clouddocs.f5.com/products/waf-declarative-policy/schema_v17_1.html
[faq-f5-xc-waf]: https://docs.f5.com/distributed-cloud/how-to/app-security/web-app-firewall/
[faq-f5-xc-service]: https://docs.f5.com/distributed-cloud/how-to/app-security/service-policy/
[faq-f5-xc-lb]: https://docs.f5.com/distributed-cloud/how-to/app-networking/http-load-balancer/
[faq-f5-xc-ddos]: https://docs.f5.com/distributed-cloud/how-to/app-security/ddos-tsa-detection/

## Why can a blocked client receive an inaccurate retry time?

**Applies to the current v0.4.1 candidate; device timing is not verified.** The default `block_seconds` is 600 seconds. The candidate's JSON response currently reports the configured 600 seconds even when some time has passed; this is not a measured remaining lifetime.

For example, if a block starts at 10:00 and would otherwise expire at 10:10, a client retrying at 10:09 has roughly 60 seconds remaining. The response still says `retry_after: 600`. A client that waits the full reported 600 seconds retries at 10:19, nine minutes after the example block would have expired. Actual expiry and concurrent behavior need authorized device tests.

Ordinary blocked lookups already use `-notouch`: those retries do not renew the idle timeout. A separate block-creation path can replace an existing block, for example when requests already in flight complete later.

### Fixed or renewable block?

| Example | Fixed expiry from first block | Renewable on qualifying block creation |
|---|---|---|
| Block begins 10:00 for 10 minutes | Expires 10:10 | Initially expires 10:10 |
| Later qualifying in-flight creation at 10:00:05 | Still 10:10 | Could move to 10:10:05 |
| Ordinary blocked retry at 10:09 | Does not extend | Does not extend through the current `-notouch` lookup |

Fixed expiry gives a more predictable recovery time; renewable expiry may keep a source blocked longer after qualifying activity. Either way, expiry does not exempt the source: subsequent traffic can trigger a new block. Shared NAT users may be affected together because an IP address is not an individual user identity.

**Open choices:** fixed versus renewable expiry, and whether/how to report the actual remaining time. Neither is approved yet. The violation-counting window is a separate decision: changing it changes which violations accumulate toward a block. The timing examples are explanatory, not device test results or a promised policy.

## What is the current version?

v0.3.8 is the latest published release. The `dev` branch contains post-release hardening that has not yet been promoted or tagged, currently at internal version `0.3.8.1`: every `SWAGWAF|` event carries a quoted `policy="..."` verdict field and all 429 `retry_after` values derive from the configured block/window seconds.

## Which BIG-IP versions are supported?

The current direct QA evidence covers BIG-IP 17.5. v0.3.2 replaced the `matches_regex` class operator removed in v17.x and changed optional data-group names to variable references. Test the iRule on the exact target TMOS release before production promotion; broader compatibility is an implementation goal, not verified evidence from this repository.

## Are data groups required?

No. If `dg_swagwaf_jailbreak_patterns` is absent at `RULE_INIT`, the iRule uses its 13-pattern static fallback. If `dg_swagwaf_trusted_sources` is absent, normal rate limiting applies to every source. The two optional data groups fail independently.

## What does a trusted source bypass?

Rate limiting only. TLS enforcement, XFF sanitation, prompt-injection inspection, response hardening, and structured logging remain active. The trusted-source data group is not a general WAF allowlist.

In v0.3.8, the forwarded XFF header is rewritten before reaching the backend, but the client-submitted XFF and request URI are logged without field escaping. The `dev` branch sanitizes those values before structured logging, unifies every HTTP event onto one canonical field set, and adds a `true_client` field. `true_client` equals the verified L4 peer unless that peer is listed in the optional `/Common/dg_swagwaf_trusted_proxies` data group, in which case the left-most `X-Forwarded-For` entry is logged as the origin client. This derivation is for logging and ISA traceability only; rate-limit enforcement still keys on the verified L4 peer. Never trust XFF from a peer that is not vetted infrastructure you control.

## Should each iRule or application have its own trusted-source data group?

No. Every supported SwagWAF variant should consume the one canonical `/Common/dg_swagwaf_trusted_sources` object. Per-rule copies create policy drift, duplicate approvals, and inconsistent incident response.

## Can one data group include or nest another data group?

SwagWAF treats an internal data group as a flat policy object; record values are metadata, not pointers to other groups. If several owners contribute entries, the automation layer should validate and render their approved records into one canonical union. Do not build copy-of-copy or nested exception lists on BIG-IP.

## Can trusted-source records be hosts and CIDRs?

Yes. The canonical group is `type ip`, so records may identify an individual host or a network prefix. Each governed record should carry `owner`, `service`, `ticket`, and `expires` metadata. Do not put secrets, pipes, quotes, or newlines in metadata values.

```text
"192.0.2.0/24" {
  data "owner=EXAMPLE;service=SYNTHETIC;ticket=CHG0123456;expires=2026-12-31"
}
```

## When does the iRule recognize a new or replaced data group?

Data-group readiness is probed in `RULE_INIT`. After deploying a previously absent group, reinitialize the specific rule so the readiness flag is refreshed:

```bash
tmsh modify ltm rule /Common/ADMIN-SwagWAF { }
```

A normal record update to an already available group does not require a second policy object. Confirm the startup log and matched behavior after every deployment.

## Why can a block outlive its expected duration?

Before v0.3.8, an ordinary `table lookup "block:$ip"` touched the entry on every retry. A continuously retrying monitor could therefore renew the idle timeout indefinitely. v0.3.8 uses `table lookup -notouch` so a blocked request cannot renew that timeout.

## Does raising `max_requests` clear an existing block?

No. Changing the threshold affects new request accounting; it does not delete existing `block:<ip>` or `viol:<ip>` state. Reloading configuration re-runs `RULE_INIT` but also does not prove that TMM table state was purged.

When a source matches the trusted-source policy, v0.3.8 deletes that source's block and violation entries before continuing with the remaining WAF controls. For untrusted sources, use a reviewed iRule-side operational mechanism or wait for verified expiry.

## Can generic iRule table state be shown or deleted with tmsh?

Do not rely on `show ltm table` or `delete ltm table all`; those are not valid generic tmsh modules for arbitrary iRule `table` state. Preserve device output when diagnosing state and validate any operational command against the target TMOS version or official F5 documentation.

## Are all timeout values verified?

No. v0.3.8 preserves the BIG-IP 17.5 QA-pilot Tcl, where millisecond request-window values are also passed to BIG-IP table idle-timeout arguments. The `-notouch` change prevents blocked retries from renewing the block entry. The `dev` branch now separates millisecond timestamp arithmetic from second-based table timeouts, but save/compile and controlled expiry validation remain open. The HTTP `retry_after` value states configured policy intent, not proof of observed expiry duration.

## What about the full and lite iRule variants?

The v0.3.8 POC changes only `/Common/ADMIN-SwagWAF`. The independently created `/Common/Admin-SwagWAF_lite` remains unchanged until its owner and purpose are confirmed. Continuing lite-rule throttle events are evidence for convergence, not a reason to create a second exception list.

## How is a data group deployed?

The reference artifacts can be merged with tmsh on BIG-IP or pushed with the Python iControl REST helper. The helper previews by default and changes nothing until you add `--apply`:

```bash
python3 examples/data-groups/update-dg.py <bigip-host> <username> \
  examples/data-groups/dg_swagwaf_trusted_sources.conf --ca-bundle /path/to/ca.pem
```

Preview reads the destination, so even a preview needs authorized access. Enter the password only at the terminal prompt. After approval, `--apply` skips a matching group, snapshots an existing group before replacement, or creates a missing group without a snapshot. It compares readback and reports high-availability sync status; it neither saves configuration nor triggers sync. If the outcome is ambiguous, verify the live state before acting. See the [operator guide](examples/data-groups/README.md#automation--update-dgpy) and [offline test limits](.HANDOFF/SESSIONS/261216-v041-delivery-continuation/TESTING.md). No live device verdict is available.

## What should ISA see in logs?

Security events use `SWAGWAF|EVENT|key=value` records. Trusted matches emit `SWAGWAF|TRUSTED_SOURCE` with source, matched host/CIDR, sanitized policy metadata, XFF values, destination, VIP, method, URI, and `action=rate_limit_bypass`.

The original client-supplied XFF is captured as `client_xff` before SwagWAF replaces the forwarded header with the TCP source. A `client_xff` value different from `src` is an investigation signal, not proof by itself of malicious intent.

## If F5 syslog is forwarded to a SIEM, how can events be aggregated by hour to see if something is wrong?

For Sumo Logic, set the GUI time range to cover the desired before-and-after period, then run this query. The GUI range selects which messages are searched; `timeslice 1h` groups those messages into hourly buckets.

```text
_datatier=all AND "F5" AND "SWAGWAF"
| parse regex "Rule\s+(?<irule>\S+)\s+<[^>]+>:"
| parse regex "SWAGWAF\|(?<event>[^|]+)\|"
| timeslice 1h
| formatDate(_timeslice, "MM/dd-ha") as hour
| count by _timeslice, hour, irule, event
| sort by _timeslice asc, irule asc, _count desc
```

Keep `_timeslice` in the aggregation and sort even when displaying the friendlier `hour` value. Sorting only the formatted label can produce alphabetical rather than chronological results. While troubleshooting a parser, add `nodrop` after each `parse regex` expression so unmatched messages remain visible.

The equivalent workflow in Splunk is `rex`, `bin _time span=1h`, and `stats count by _time irule event`. In Datadog or Elastic, first extract `irule` and `event` from the raw message with a log pipeline or ingest parser, then graph a count grouped by those fields in one-hour intervals. Parser syntax and index names are deployment-specific; confirm them against one raw forwarded message before saving a dashboard or alert.

A post-cutover interval containing only `TRUSTED_SOURCE` confirms that the iRule is executing and trusted traffic is matching policy. It does not exercise or prove the `TRACE`, `RATE_LIMITED`, `BLOCKED`, or `BLOCKED_REPEAT` paths. If ordinary traffic is not expected during the observation window, run controlled QA tests from an untrusted source and verify each expected event rather than treating an empty category as a pass or failure.

For trusted-source post-deploy checks with SIEM-visible test identifiers, see the [`tests` runbook](tests/README.md). It provides a zero-install curl example and a standard-library Python suite that also works with pytest when pytest is available.

## How should self-service exceptions work?

An intake form or spreadsheet may collect requests, but it is not authoritative state. Approved records should live in Git or an authoritative ServiceNow table, then AAP should validate and reconcile the complete canonical data group. Production additions, CIDR expansions, and cross-owner deletions require approval and audit evidence.

## How should rate limiting be tested?

Use an untrusted source in QA and send more than the configured threshold within the configured window. v0.3.8 defaults to 100 requests per window, so old 12- or 15-request examples do not exercise the limiter. A trusted source should instead produce `SWAGWAF|TRUSTED_SOURCE` and no new rate-limit block.

The `$VIP` value may include a non-default HTTPS port, for example `https://example.test:8443`. Avoid active burst tests against production VIPs.
