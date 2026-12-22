# SwagWAF v0.4.1 production-canary candidate packet

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Candidate/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Candidate identity, reproduced discovery gap, proposed contracts,
#     acceptance evidence and production-canary return instructions.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.1-rc.261222.1
# TARGET:   SwagWAF v0.4.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current acceptance evidence | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| ADM01 delivery packet | [Parallel-delivery instructions at 6543f85](https://github.com/LogicWizards/SwagWAF/blob/6543f85e1ddca67184e15065c18d1603c90d61ab/.HANDOFF/SESSIONS/261222-ADM01-Parallel-Delivery/README.md) |
| ADM01 independent evidence | [Canary receipt and Windows findings at 6543f85](https://github.com/LogicWizards/SwagWAF/blob/6543f85e1ddca67184e15065c18d1603c90d61ab/.HANDOFF/SESSIONS/261221-ADM01-Canary-Receive/README.md) |
| Requirements and existing decisions | [Specification](../../SPEC-v0.4.x.md), [design](../../DESIGN.md) |
| Prior candidate and rollback detail | [Anonymous-canary handback](../261222-MAC09-Canary/README.md) |
| Test record for this candidate | [TESTING.md](TESTING.md) |
| Full device cases and AS-BUILT | [Device test handoff](../../../docs/testing-v04-device.md) |

## Candidate and evidence

| Item | Current state |
|---|---|
| Revision | `0.4.1-rc.261222.1` |
| Canary response header | `X-SwagWAF-Build: v0.4.1-rc.261222.1` |
| Source commit | `d779583b1a1e659fcbfe38b450842675555908ae` on `feature/v0.4-policy-control` (local; publication not yet claimed). |
| Source LF SHA-256 | `cf81a7de0f73be1bbe194efa9ed2ccd5a96129f8610b6680ba86c1d5aed9511a` for `src/iRule-SwagWAF.tcl`, verified against the committed Git blob. |
| Local iRule suite | **61 passed**, including the pre-existing-block reproduction; Tcl stubs, not BIG-IP. |
| Complete suite | **80 passed, zero failed, five skipped; exit 0** on macOS, rerun against the committed source. See [TESTING.md](TESTING.md). |
| ADM01 latest packet | **RECEIVED** — fetched `origin/review/261221-adm01-canary` at `6543f85` and read its packet and independent test record. It builds on the previous `00ddf0c` delivery tip without intervening source/test changes. |
| Windows independent suite | **FAIL on prior source** — ADM01 reports 84 discovered, 78 passed, one snapshot POSIX-mode assertion failed and five skipped; its synthetic DACL probe does not establish effective access for arbitrary destinations. ADM01 owns Windows snapshot investigation. |
| Device and review | Exact source not compiled or tested on BIG-IP. Independent final-candidate review, Windows ACL, SIEM, HA, rollback and visual approval remain open. |

The preceding candidate `d47507b5ebfa13063d3b6b356f731560a2c8d762` used revision `0.4.0.2`, marker `v0.4.1-qa-261221-01` and LF SHA-256 `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`. This candidate changes only the source revision/update entry and marker; its tests update the expected marker and reproduce the old-block gap. Do not associate the old marker or hash with the new bytes.

This is a release candidate for the owner's production-canary direction, not acceptance of unfinished requirements. The marker is non-secret identification, not authentication. It is per-VIP opt-in and is not added to iRule-generated `HTTP::respond` replies. A later documentation commit will not change this source identity.

## Pre-existing block: reproduction and bounded proposal

The local test `test_untouched_preexisting_block_is_invisible_until_retry` preloads a live block on VIP A without an index entry. A request on VIP B succeeds, its next request creates a block, and **no overlap warning** is emitted; a later blocked retry on A indexes it and emits the warning. The observed stub result is `200 429 0 429 1`. This reproduces the gap, not BIG-IP table semantics. `GLOBAL` activation can likewise be delayed; lack of a warning is not evidence that no other VIP is blocked.

**Recommended bounded discovery, not implemented:** define a dedicated string data group of participating, fully qualified VIP names. On a newly created local block, and on a blocked retry at most once per client/VIP per five seconds, check the existing block key for each configured participant using non-touching lookups. Limit the group to 32 entries; check its type and size before enumeration. For a wrong type, unreadable group, malformed name or more than 32 entries, perform no partial scan, emit a bounded `DISCOVERY_INCOMPLETE` diagnostic, and preserve existing local enforcement and existing index behavior. Missing or empty configuration likewise means discovery is incomplete, not proof of no other block. Use the existing warning and `GLOBAL` preference rules for detected overlaps; do not renew block timeouts or clear state. No traffic is sent to other VIPs.

This proposal covers only configured participants with readable state. It cannot guarantee discovery of a VIP omitted from the group, simultaneous blocks until a later eligible retry, an unavailable or unsynchronized peer, or a block that expires between reads. It adds at most 32 candidate-block lookups per eligible scan plus group access and existing processing; actual TMM cost, grouping semantics, concurrency, IPv6/route-domain keys, lifetime handling and HA/mirroring require target validation. Before implementation, the owner/F5 operator must approve the participant inventory, scan cap and frequency and the diagnostic/fallback behavior; the tester must validate supported group commands and load on the target. Until then this is a precise proposal, not a fix.

## Recommended reset and control contract

**Proposed, not implemented or approved.** Reuse the established management-plane tooling and identity provider. A management-only authenticated control service sends a single authorized operation to a dedicated management-isolated BIG-IP control iRule that can access SwagWAF runtime tables; never expose control on an application VIP. This bridge is a design proposal: whether the platform, network isolation, operator identity and replay protection support it is unverified. Do not assume a generic REST or tmsh endpoint can mutate arbitrary iRule tables.

The service requires an authenticated principal, per-action and per-target authorization, unique operation ID, expiry, explicit target and scope, and an audit record. It rejects missing or ambiguous selectors, unauthorized or replayed requests and unconfirmed all-VIP operations before mutation. `inspect` and `preview` are read-only; `apply` is tied to a short-lived preview and explicit confirmation. Return a per-selected-item outcome of `changed`, `already_absent`, `denied`, `conflict` or `unknown`, with counts, request ID and audit reference. Timeout or unknown outcome requires readback/reconciliation, not a retry through another transport.

Recommended request fields are `operation_id`, `action`, `target`, authenticated `principal`, `selectors` (`vip`, `client_ip`, `all_vips` as applicable), `state_categories`, `preview_id`, `expires_at` and explicit `confirm`; the server derives the principal from the authenticated channel, never an untrusted request body. Propose a 60-second preview lifetime and atomic replay rejection per target. Result fields are `operation_id`, `target`, `outcomes`, `observed_at` and `audit_reference`. Audit the principal, validated scope, chosen categories, decision and outcome without credentials. Verify the proposed bridge and identity mapping on the target before implementation.

| Operation | Proposed exact scope |
|---|---|
| Unblock client on VIP | Require partition-qualified VIP and resolved client IP. Remove that local block and its matching index member only; do not clear counters, violation state, another VIP or global block. Report if another active state may immediately block the client again. |
| Reset selected client/VIP | Require VIP and client plus explicit selection of `block`, `violations`, `observe-violations` and/or `rate-counters`. Only selected state changes; report any surviving global block separately. |
| VIP reset | Require exact VIP, preview and explicit chosen state categories; never mutate policy data groups or unrelated tables. |
| Client across VIPs / all-VIP reset | Require explicit `all_vips`, confirmation, target inventory and state categories. A global block is only removed by an explicitly global client operation; never infer global scope from a VIP-specific request. |

Current state has no proven complete enumeration for VIP-wide or all-VIP operations. Broad operations must return **BLOCKED** until a tested bounded index or generation design covers old state, concurrent operations, expiry, active connections and HA; never claim a complete reset from the existing warning index. Verify deny/replay, repeated operation, partial failure, freshness, client/VIP isolation and unrelated-state preservation.

**Approval needed:** the responsible security and F5 owners must select/approve the management bridge and identity/authorization mechanism and confirm the proposed IP-only/global scope and state-category semantics. Existing decisions on explicit scope, all-VIP confirmation and no automatic config-sync do not need reopening.

## Recommended notification contract

**Proposed, not implemented or approved.** Keep current structured syslog as primary and reuse the existing SIEM pipeline; a separate managed notifier handles optional SMTP outside TMM. Default mode is `SIEM_ONLY`; SMTP is disabled until configured. No credentials, recipient lists or message bodies are held in the iRule.

Start with `BLOCKED` and `MULTI_VIP_BLOCK_WARNING` events. Deduplicate notifications for 60 seconds per event type, VIP, selected client and reason; retain counts of suppressed events. Limit notifications per configured destination and surface queue overflow rather than silently dropping it. For SMTP, use a managed relay with transport protection and credentials from the approved secret store; retry transient failures at most three times with increasing delay, then record a terminal failure for operator action. Explicitly report `disabled`, `queued`, `accepted_by_relay` or `failed`; relay acceptance is not proof of mailbox delivery. Redact payloads, query strings and credentials from notification content; retain event identifiers and restricted evidence references. Test deduplication, separate VIPs/clients, disabled mode, relay failures, rate limits and actual receipt independently.

Recommended event fields are a notifier-assigned `event_id`, observed timestamp, event type, VIP, selected client, reason, preference, action and restricted evidence reference. Do not assume the current iRule emits an event ID. Proposed initial limits per destination are ten notifications per minute, a queue of 1,000, and at most three retries after 30, 60 and 120 seconds; queue saturation and final failure raise an operator-visible health signal. These values and the actual channel are proposals, not existing configuration or delivery evidence.

**Approval needed:** SIEM/operations owner confirms the existing delivery path, event subscriptions, destinations and retention; security/owner approves the proposed deduplication, rate/retry bounds and content. SMTP remains in v0.4.1 and is not silently deferred.

## Acceptance and canary return

| Area | Evidence now | Still required |
|---|---|---|
| Revision and marker | Header, marker, committed Git blob and LF hash agree; 61 local iRule tests and the 85-test full suite ran locally. | Publish/transfer the commit, target readback and independent review. |
| Timers, retry and cross-VIP | Prior candidate has local stub coverage; missing old-block discovery reproduced. | Target compile and bounded rate/block/expiry checks; warning and preference tests on two isolated VIPs; reconcile the old-block gap. |
| Reset/control and notifications | Contracts above are proposals only. | Owner/security approval, implementation, automated and integration tests. |
| Data-group safety and Windows | ADM01 independently reports 78 passes, one snapshot-mode failure and five skips on prior candidate `d47507b`; synthetic DACL evidence is limited. | Deployment-lane pre-write guard and adapter, actual response shapes and Windows effective ACL verification. Do not duplicate ADM01's deployment helper. |
| Production canary and closeout | Owner directed production-canary testing. | Exact source identity, operator coordination, device/SIEM evidence, rollback, AS-BUILT and approved visual. |

For ADM01, once the owner publishes or otherwise transfers the commit:

1. Fetch `feature/v0.4-policy-control` into a clean worktree at source commit `d779583b1a1e659fcbfe38b450842675555908ae`, verify the LF SHA-256 above and run the complete registered PyST suite with device switches unset. Record command, versions, discovered tests, pass/fail/skip counts and exit status; do not weaken the Windows snapshot assertion.
2. Coordinate the production-canary target, approved source and request counts, monitoring, stop conditions, group fixture, HA effects and rollback. Preserve original ordered attachments, exact rule source, complete group records or confirmed absence, and control-VIP state. ADM01's deployment helper owns the device write/readback; the SwagWAF example updater is not established production-safe.
3. Compile/load and read back the exact committed source. In the isolated canary's partition-qualified `<VIP>_DG` string group, preserve other records and set `canary_build_header=1`. Missing groups are not created by the iRule. Read back the source, ordered attachment and group. Request the anonymous IIS root once with trusted TLS configuration:

   ```sh
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=baseline"
   ```

   Expect HTTP 200 and exactly one `X-SwagWAF-Build: v0.4.1-rc.261222.1`. Correlate with the device's `CLIENT_IDENTITY` event and actual SIEM receipt; generic headers are not candidate identity. Test marker removal/disablement on new and reused connections after propagation, and distinguish in-flight responses.
4. For separately scoped bounded enforcement testing, use an isolated test client with no trusted-source or observe exemption and no pre-existing block, plus per-VIP records `max_requests=1`, `window_ms=10000`, `violation_threshold=2`, `violation_window_seconds=60`, `block_seconds=15`, `settings_cache_ms=1000`, `cross_vip_action=WARN_ONLY` and `canary_build_header=1`. After settings propagation, send these requests promptly within ten seconds:

   ```sh
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate1"
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate2"
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate3"
   ```

   Expect 200, then 429 `RATE_LIMITED`, then 429 `BLOCKED`; each 429's positive `Retry-After` must equal the JSON `retry_after`. One blocked retry approximately five seconds after block creation should have a lower remaining interval; a clean request after the original 15-second block and 10-second rate window plus measured uncertainty should return 200. The marker is not expected on an iRule-generated 429. If timing or initial state is uncertain, mark the case BLOCKED rather than claiming a result.
5. If two isolated VIPs are in scope, independently establish overlapping local blocks for the same selected client and correlate both VIPs and `WARN_ONLY` with `MULTI_VIP_BLOCK_WARNING`; verify that only one VIP's block does not by itself block the other. The old-block discovery gap above remains open. Stop on unexpected control changes, failed readback, double enforcement, lost correlation, unsafe behavior or an ambiguous write.
6. The rollback owner restores the recorded attachment order and exact per-VIP group state, verifies both HA members and control/canary health, and cleans up only approved temporary fixtures and privileges. Runtime counters are not restored by configuration snapshots. Return a per-case **PASS / FAIL / BLOCKED** table with commit, hash, marker, test time, input, expected and observed result, evidence reference, review findings, Windows result, rollback and cleanup. Do not expose operational secrets or raw restricted logs in this repository.
