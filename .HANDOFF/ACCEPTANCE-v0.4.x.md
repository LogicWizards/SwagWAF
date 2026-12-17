# SwagWAF v0.4.1 Acceptance Evidence

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/ACCEPTANCE-v0.4.x.md
# --------------------------------------------------------------------------
# ABSTRACT: Current acceptance-to-test and evidence status for v0.4.1.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

The [specification](SPEC-v0.4.x.md#topic-5-acceptance-criteria) is authoritative. **Not code-complete or accepted.** The Evidence (UTC) column is observed evidence, not a list of planned passes. The last column maps to [test cases and verdicts](../docs/testing-v04-device.md#test-evidence-and-verdicts) for the authorized tester or owner. No target results have been received.

## Local evidence

The restricted log `swagwaf-test-kTLGwCYG` covers the [52-test baseline and iRule hash](SESSIONS/261216-v041-delivery-continuation/README.md#261216-ipv6-state-identity). The [wrap run](SESSIONS/261216-v041-delivery-continuation/TESTING.md) confirmed the 261217 01:49:06 UTC rerun totals: **65 discovered, 60 passed, zero failed, five skipped, exit 0**. The [iRule tests](../tests/python/test_irule_vip_isolation.py) use local Tcl stubs (41 passed). The [data-group tests](../tests/python/test_update_dg.py) cover parsing (six passed) and validation and mocked reconciliation (13 passed). All five [post-deploy tests](../tests/python/test_post_deploy.py) skipped without a target. These results do not establish device semantics.

## Acceptance matrix

Percentages are coarse evidence-stage markers, not measured completion: **0%** = no implementation or measurement evidence for the criterion; **25%** = planning or a narrow prerequisite only; **50%** = partial local implementation/evidence with major acceptance work outstanding. No ✅ is shown until the complete criterion is verified and accepted. Test evidence is dated to the recorded full offline run, **261216 09:12:33 UTC**, except AC-11, which cites the later **261217 01:49:06 UTC** rerun; other entries show the checkpoint date only because an exact time was not established.

| Status | Criterion | Evidence (UTC) | Required verification or blocker (not run) |
|:---:|---|---|---|
| 50% | Acceptance-Criterion-01 [AC-01] Baseline and migration | 261216 09:12:33 — `test_legacy_blocks_are_not_migrated_or_deleted` | Tests 02, 03: compare no-policy responses/events and verify cold start without altering legacy state. |
| 50% | Acceptance-Criterion-02 [AC-02] Settings inheritance | 261216 09:12:33 — `test_settings_inherit_shared_and_sparse_vip_override`, `test_empty_setting_inherits_and_invalid_setting_rejects`, `test_wrong_type_settings_group_rejects_without_changing_other_vip`, `test_deleted_override_inherits_after_cache_refresh` | Tests 02, 07: verify effective values, rejection, diagnostics and refresh on target. Numeric maximums remain open. |
| 50% | Acceptance-Criterion-03 [AC-03] VIP isolation | 261216 09:12:33 — `test_rate_state_is_isolated_between_vips`, `test_injection_violations_are_isolated_between_vips`, `test_injection_block_does_not_block_another_vip`, `test_requests_in_same_millisecond_are_all_counted` | Tests 03, 13, 14: verify partition, concurrent counters, blocks and high availability (HA). |
| 50% | Acceptance-Criterion-04 [AC-04] Source modes | 261216 09:12:33 — `test_valid_exception_overrides_trusted_source_bypass`, `test_malformed_exception_enforces_even_for_trusted_source` | Tests 04, 06: confirm most-specific match and expiry. Other modes and full deny/bypass precedence need decisions and implementation. |
| 50% | Acceptance-Criterion-05 [AC-05] Shared egress | 261216 09:12:33 — `test_shared_source_observes_rate_and_rejects_payload`, `test_dg_high_injection_rejected_without_observe_block`, `test_existing_block_is_honored_when_observe_is_enabled` | Tests 04, 04a, 05, 06: verify aggregate behavior, existing block expiry, rejection without new shared block, diagnostic timing and controls. |
| 50% | Acceptance-Criterion-06 [AC-06] Trusted identity | 261216 09:12:33 — `test_trusted_proxy_resolves_each_client_and_isolates_rate_state`, `test_trusted_proxy_invalid_header_uses_peer_with_bounded_diagnostic`, `test_proxy_source_exception_applies_to_resolved_client_only`, [IPv6 regressions](SESSIONS/261216-v041-delivery-continuation/README.md#261216-ipv6-state-identity) | Tests 07a, 08: confirm authenticated topology, intermediaries, origin overwrite, address parsing, route domains and stream isolation. Stub IP validation is permissive. |
| 50% | Acceptance-Criterion-07 [AC-07] Backend aliases | 261216 09:12:33 — `test_direct_spoof_is_ignored_and_all_aliases_are_replaced`, `test_ipv6_forwarded_client_and_duplicate_headers_are_normalized`, `test_trusted_proxy_valid_ipv6_and_missing_input` | Test 09: independent backend capture of all three aliases. Additional formats including `Forwarded` need contract and coverage. |
| 0% | Acceptance-Criterion-08 [AC-08] Scoped unblock | 261216 — No implementation evidence. | Test 10: select bridge and clearing semantics; prove only the requested VIP/client state changes. |
| 0% | Acceptance-Criterion-09 [AC-09] Scoped reset | 261216 — No implementation evidence. | Tests 10, 07: approve reset semantics; verify preview, repeated and concurrent results, freshness and preservation of unrelated state. |
| 0% | Acceptance-Criterion-10 [AC-10] Control authorization | 261216 — No implementation evidence. | Test 10: approved bridge, denial and audit outcomes, replay protection and zero unintended changes. |
| 50% | Acceptance-Criterion-11 [AC-11] Data-group operations | 261217 01:49:06 — [Six parser and 13 safety tests](SESSIONS/261216-v041-delivery-continuation/TESTING.md#how-the-big-ip-stand-in-works) passed. Preview and equal destinations do not write. Updates snapshot existing records before one write, compare readback and check sync. No retry after ambiguity. Eight deliberate faults detected separately. | Test 11 on a real BIG-IP: the `rest` transport and `cm/sync-status` response shape are unverified, `copy-dg` is not implemented, and HA sync, repeat no-op and ambiguous-outcome behavior need device evidence. |
| 50% | Acceptance-Criterion-12 [AC-12] Policy freshness | 261216 09:12:33 — `test_cached_exception_expires_before_cache_timeout`, `test_exception_removal_takes_effect_after_cache_refresh`, `test_settings_cache_override_refresh_and_block_retention` | Tests 07, 07a, 10: measure new/reused connections, concurrent streams, propagation, expiry and reset behavior. |
| 50% | Acceptance-Criterion-13 [AC-13] Event provenance | 261216 09:12:33 — `test_client_identity_event_is_emitted_for_clean_request`, `test_identity_log_bounds_forwarded_chain_and_request_uri` | Tests 07a, 12: field completeness, parser compatibility and actual SIEM correlation with backend evidence. |
| 0% | Acceptance-Criterion-14 [AC-14] Target validation | 261216 — Source digest only; no target evidence. | Tests 01, 13, 14: exact compile, expiry, HA, mirroring and rollback after authorized handback. |
| 0% | Acceptance-Criterion-15 [AC-15] Performance | 261216 — No measurement. Deferred, not waived. | Test 17: owner-approved numerical budget and comparable workload measurements required. |
| 50% | Acceptance-Criterion-16 [AC-16] Complete PyST suite | 261216 09:12:33 — [Offline results](#local-evidence); all five device tests skipped. | Test 15: rerun on the exact candidate. Required integration tests must execute and pass, not skip. |
| 25% | Acceptance-Criterion-17 [AC-17] Visual and runbook | 261216 — [AS-BUILT checklist](../docs/testing-v04-device.md#as-built-checklist) prepared, not executed. | Test 19: owner selection, reviewable draft, final approval, links and operator walkthrough. |
| 25% | Acceptance-Criterion-18 [AC-18] Timers | 261216 09:12:33 — `test_expired_timestamp_counts_are_removed` covers rate timestamps only. | Test 13: block and violation window decisions, remaining duration, repetitions and concurrency. |
| 0% | Acceptance-Criterion-19 [AC-19] Notifications | 261216 — No implementation evidence. | Test 18: owner-approved out-of-band design, disabled mode, deduplication, limits, receipt and failure evidence. |
| 25% | Acceptance-Criterion-20 [AC-20] Dark launch and canaries | 261216 — Rollout plan only. | Tests 01, 14, 20: source identity, no double enforcement, unchanged controls and rollback under separate approvals. |
| 0% | Acceptance-Criterion-21 [AC-21] Short throttle | 261216 — No short-throttle implementation evidence. | Test 16: approve threshold, response, interval and recovery; verify shared-source policy and nonblocking behavior. |

## Limits and review disposition

The candidate counts same-millisecond requests rather than overwriting them; local stubs pass, but device behavior and performance are unverified. Known risks include the non-atomic count-then-increment sequence, renewing violation windows, and block-creation paths that can replace an existing block. Shared-egress observe behavior is implemented in the candidate and tested with local stubs only; BIG-IP compile and runtime behavior remain unverified. The example `update-dg.py` has been rewritten (preview by default, TLS verification on, snapshot before apply, one mutation, readback, HA sync check) and is verified against local mocks only; it has not been run against a BIG-IP and `copy-dg` is not implemented, so the deployment-control contract is not yet satisfied.

**261215 historical review:** the confirmed Cloudflare input is `X-Client-IP`, not the earlier presumed `True-Client-IP`. At reviewed commit `4683fb2`, the candidate selects XFF or the peer and keeps peer-keyed enforcement. It does not implement the confirmed input or resolved-client enforcement. The owner's Decision-36 in [DESIGN](DESIGN.md#decision-36-trusted-proxy-client-resolution-supersedes-d-34-in-part) supersedes the earlier direction: trusted proxies supply the configured input; throttle the resolved client, not the proxy collectively. Direct/untrusted traffic uses the peer. Proxy membership is not a blanket bypass.

Independent reproduction at `4683fb2`: 28 passed, five device tests skipped. Eight additional offline probes yielded six passes and two expected failures (missing settings inheritance and the then-presumed True-Client-IP input). The historical header probe is not a new X-Client-IP runtime test. No device, backend or SIEM integration evidence was obtained.

The subsequent uncommitted candidate passes the settings and confirmed client-input tests locally, including IPv6 peer comparison and state identity. The preliminary HTTP/2 context concern remains open. Neither the earlier review nor these tests replace independent review of the exact final tested commit. Record reviewer, findings, dispositions, retest and remaining gates before handback. Acceptance and production approval are not waived.
