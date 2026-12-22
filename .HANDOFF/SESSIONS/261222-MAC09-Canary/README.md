# SwagWAF v0.4.1 anonymous-canary handback

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Canary/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Provisional tester checklist and explicit remaining release gates.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| ADM01 instructions and baseline | [Anonymous-canary handback at 488684f](https://github.com/LogicWizards/SwagWAF/blob/488684f/.HANDOFF/SESSIONS/261221-ADM01-Anonymous-Canary-Handback/README.md) |
| Current acceptance evidence | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| Full test cases and AS-BUILT | [Device test handoff](../../../docs/testing-v04-device.md) |
| Local run and independent review | [TESTING.md](TESTING.md) |
| Current state | [STATE.md](../../STATE.md) |

## Situation and background

ADM01 reports the dedicated IIS-backed virtual server (VIP) returned anonymous HTTP 200 and a collector listed a SwagWAF attachment. The prior source was a different experiment; generic security headers do not identify this candidate. The earlier baseline bypassed certificate verification, so it did not establish TLS trust. Protected-application login remains separate from this HTTP-level work. The VIP is on a production cluster.

## Assessment and identity

**v0.4.1 release candidate for production-canary testing; not yet accepted.** Source and tests are frozen for this QA round at commit `d47507b5ebfa13063d3b6b356f731560a2c8d762` on `feature/v0.4-policy-control`. The iRule SHA-256 is `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`, mapping `X-SwagWAF-Build: v0.4.1-qa-261221-01` to those source bytes. The local suite and limits are in [TESTING.md](TESTING.md). The literal is not a hash, secret, authentication, or bypass. This candidate has not been compiled or deployed on a device. If source changes, recompute the hash and repeat testing; do not reuse this mapping. Unfinished scope and acceptance gates remain listed below.

The marker is emitted only for an ordinary backend response through an opted-in VIP. A VIP string settings group named `<partition-qualified VIP name>_DG` enables it with `canary_build_header=1`; missing, empty or `0` disables it and the shared defaults group cannot enable it. On each request the marker setting is read independently of the ordinary settings cache. An invalid value rejects the affected request with HTTP 503 and a bounded settings diagnostic. An enabled response removes same-name backend headers before inserting one marker. An in-flight response can retain the setting captured by its request; HTTP/2 stream isolation and actual appliance behavior are not established. iRule-generated `HTTP::respond` replies do not traverse `HTTP_RESPONSE`; correlate enforcement with request identifiers and device events instead of expecting the marker on 429 replies. The iRule does not create missing groups.

## ADM01: receive and return

1. Fetch `origin/feature/v0.4-policy-control` and read this handback and [TESTING.md](TESTING.md) from the branch tip. Use a clean, separate checkout or worktree at source commit `d47507b5ebfa13063d3b6b356f731560a2c8d762` to run QA; do not overwrite existing work. Confirm the iRule SHA-256 above before testing. The handback is a later documentation commit, not a change to the tested source.
2. Independently run the full PyST suite for that checkout and capture interpreter, runner, command, source hash, pass/fail/error/skip counts and exit status. Recheck the known Windows snapshot-mode failure and effective ACL without weakening the test. Review the exact checkpoint, especially marker opt-in, invalid values, cached-connection changes and HTTP/2 limitations. Report defects and uncertainty separately from device findings.
3. Under the owner's production-canary direction, coordinate the exact target and test scope with the operators and use the device checklist below: source readback and compile, marker and anonymous baseline first, then bounded fixed-rate/block/expiry tests and cross-VIP warnings where two isolated VIPs are in scope. Keep `WARN_ONLY` as the selected default. Mark any unavailable target, scope or prerequisite **BLOCKED**, not skipped-as-passed.
4. Return a per-case **PASS / FAIL / BLOCKED** table with exact source commit/hash and marker, input and timestamp, expected and actual status and retry header/body, device and SIEM evidence references, independent review findings, Windows result/ACL, approvals, rollback and cleanup outcomes, and any untested prerequisite. Keep operational details in the approved restricted record. Explicitly identify whether target source and attachment matched; generic security headers are insufficient.

## Authorized device tester checklist

The owner directed production-canary testing. Coordinate the exact production-cluster target, isolated VIP(s), source, request volume, window, fixture changes, security monitoring, HA/sync implications, stop limits and rollback with the responsible operators before action. This procedure does not replace the full [acceptance cases](../../../docs/testing-v04-device.md#test-evidence-and-verdicts). The F5 operator performs device changes/readback; the designated tester sends requests; the SIEM operator verifies delivery; the rollback owner executes recovery. Keep hostnames, addresses, credentials and raw evidence in the approved restricted change record, not this repository or chat.

1. **Receive and authorize.** Record the candidate commit, source SHA-256, marker mapping, exact VIP/pool and control VIP, current source and rule order, data groups/types/records and consumers, HA state, source identity, protected evidence location and named operators. Stop if candidate identity or any approval is missing. Do not treat the baseline or this document as permission for device access.
2. **Prepare recovery.** Before mutation, capture the complete prior rule attachment and order, source, settings groups including whether each existed, effective settings, health and HA state. Agree on the supported device-specific restore and readback procedure, sync handling and cleanup; an absent group must be restored to absence only if removal is approved and no other consumer needs it. Do not co-attach two enforcing rules, change shared production policy, trigger sync from SwagWAF tools, or clear unrelated runtime tables. Config snapshots do not restore transient counters and blocks.
3. **Compile and attach.** The F5 operator uses the approved interface and version-named object, verifies the exact source readback and SHA-256 against the tested commit, and attaches only to the approved canary in the approved order. Compare both HA members and the control VIP with the baseline. If the supported export changes bytes, resolve and document that transformation before claiming hash equivalence. If a write times out or is ambiguous, stop and reconcile by readback; do not retry through a different transport.
4. **Apply the marker fixture.** On the isolated VIP's string group only, preserve existing records and set `canary_build_header` to `1`; if the group is absent, its creation needs explicit approval and an approved supported interface. Read back the full group and attachment. The marker is not a shared-default setting. Test a control VIP without the opt-in and verify it does not acquire the candidate marker; distinguish a pre-existing backend header from the candidate's insertion.
5. **Anonymous baseline.** With the tester's trusted certificate configuration and approved URL set locally, run the following; never use `-k` as evidence of TLS trust. Each command is a separate, bounded request. Save headers, body, timestamp and return status in the restricted record.

   ```sh
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=baseline"
   ```

   Expect HTTP 200, the normal IIS response, expected security headers and exactly one `X-SwagWAF-Build: v0.4.1-qa-261221-01`. The exact literal must match the QA checkpoint mapping above. Correlate the request with `SWAGWAF|CLIENT_IDENTITY` on the correct VIP and verify actual SIEM receipt; a response header alone proves neither enforcement nor SIEM delivery. Test backend duplicate replacement only with an approved synthetic backend fixture. After approved removal or `0`, verify a subsequent new request and a reused connection no longer receive a candidate-inserted marker; allow for device configuration propagation and distinguish in-flight requests.
6. **Bounded rate and fixed-block test.** Only if specifically approved, use a test-only source that is not trusted or rate-observe exempt, and an isolated per-VIP string group with `max_requests=1`, `window_ms=10000`, `violation_threshold=2`, `violation_window_seconds=60`, `block_seconds=15`, `settings_cache_ms=1000`, `cross_vip_action=WARN_ONLY` and `canary_build_header=1`. Do not modify shared defaults. Confirm actual effective records, selected client identity, no existing block and expiration of any earlier rate window; stop if these cannot be established. On a fresh connection after propagation and cache refresh, send these three separate requests promptly and record times:

   ```sh
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate1"
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate2"
   curl --silent --show-error --dump-header - "$CANARY_URL/?swagwaf_case=rate3"
   ```

   With all three inside the ten-second window, expect 200, then 429 `RATE_LIMITED`, then 429 `BLOCKED`; on each 429 the positive integer `Retry-After` header must equal JSON `retry_after`. The first 429 reports the remaining rate window, at most 10 seconds; the block reports remaining block time, at most 15 seconds. If timing or pre-existing state invalidates the premise, stop and mark the case BLOCKED rather than adjusting production limits. Send one approved blocked retry approximately five seconds after block creation, verify `BLOCKED_REPEAT` and a reduced matching header/body interval, then wait beyond the original 15-second block and 10-second rate window plus measured clock uncertainty and send one clean request. Expect 200 without extending the block. Compare observed expiry to the initial block time, not the last retry. The local stub does not establish whether repeated exclusive adds alter a real timeout; separately test that hypothesis under approved conditions and do not claim device behavior in advance.
7. **Cross-VIP preference.** A second independently isolated VIP, same approved selected client and explicit additional authorization are required. On each VIP use the bounded fixture above and `WARN_ONLY`; after clean state, create an overlapping local block on each using the three-request sequence, then correlate `MULTI_VIP_BLOCK_WARNING`, both VIP names, effective preference and local action. Confirm a block on only one VIP does not itself block the other. `LOCAL_ONLY` and `GLOBAL` overrides, shared-default inheritance, destination exceptions, concurrency and HA require the additional [device cases](../../../docs/testing-v04-device.md#test-evidence-and-verdicts) and separate approved fixtures. Untouched pre-existing blocks may not be indexed: no warning is not evidence that no other VIP is affected.
8. **Stop and roll back.** Stop immediately for unexpected control traffic changes, duplicate enforcement, missing identity/readback, unexpected responses, SIEM correlation failure, crossed safety limits or ambiguous writes. The rollback owner restores the recorded attachment order and exact pre-change per-VIP group state using the approved interface, with the candidate detached and marker disabled or removed before wider promotion. Verify readback, both HA members/sync, canary and control health, and repeat the benign baseline. Record any transient state left to expire; never assume rollback clears it. Escalate if recovery cannot be verified.
9. **Return and clean up.** Remove only authorized temporary objects, records, test privileges and captures; verify their removal and normal monitoring. Return one per-case PASS/FAIL/BLOCKED table with candidate commit/hash, exact inputs and timings, observed status/header/body, device and SIEM evidence references, approval, deviations, rollback and cleanup. The AS-BUILT checklist in the [device handoff](../../../docs/testing-v04-device.md#as-built-checklist) remains unexecuted until completed and independently verified.

## Remaining release decisions and owners

| Gate | Status and next action |
|---|---|
| Marker candidate and identity | Local stub tests passed; the independent follow-up found no significant issues in the revised marker patch. The source commit and marker mapping above identify this limited QA checkpoint. Target behavior and independent final-release commit review remain open. |
| Scoped unblock/reset and authorization | Not implemented. Owner and F5/security operators must approve the secure runtime bridge, selector/clearing semantics including IP-only cross-VIP scope, audit and replay controls. Delivery agent implements and tests only the approved contract. |
| Notifications | Still required for v0.4.1, not deferred. Owner/security and operations must approve the out-of-band notifier/relay, triggers, configuration and failure handling; implementer then delivers and tests disabled, deduplicated and failure paths. |
| Pre-existing block discovery | Existing index cannot discover an untouched old block. Delivery agent and F5 reviewer need a safe, supported resolution and target evidence; owner must explicitly decide any change in scope. |
| Data-group guard and Windows snapshot | Approved pre-write HA guard and replaceable reader are not implemented; delivery agent needs approved live-state response shapes and guard details. Windows agents own the independent snapshot permissions failure and effective ACL verification. |
| Device, review and visuals | ADM01/F5 operators need scoped authorization and a final candidate for compile, runtime, HA, SIEM and rollback. Independent reviewer must review the exact final commit; owner must select and approve visuals and complete the AS-BUILT. |

The previous planning estimate of **70–154 active bot-hours** predates this progress and is low confidence, not a current remaining estimate or calendar promise; approval waits and device testing are additional. Re-estimate after the bridge and notification choices and target test scope are confirmed. The numerical performance budget and short throttle were already deferred to v0.4.2; no other deferral is implied.
