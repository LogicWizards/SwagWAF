# SwagWAF v0.4.1 bounded-discovery working candidate

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Bounded-Discovery/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Working candidate, authorized canary checklist and open gates.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.1-rc.261222.2
# TARGET:   SwagWAF v0.4.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Purpose | Document |
|---|---|
| Current test results and limitations | [TESTING.md](TESTING.md) |
| Complete acceptance-to-evidence matrix | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| Existing proposals for reset/control and notifications | [Previous candidate packet](../261222-MAC09-Candidate/README.md) |
| Authorized cases and AS-BUILT | [Device test handoff](../../../docs/testing-v04-device.md) |
| ADM01 instructions and independent evidence | [Published parallel-delivery packet](https://github.com/LogicWizards/SwagWAF/blob/6543f85e1ddca67184e15065c18d1603c90d61ab/.HANDOFF/SESSIONS/261222-ADM01-Parallel-Delivery/README.md) |

## Identity and status

| Item | Evidence or gate |
|---|---|
| Base commit | `973bf012b9553b018a34b821805efd191b2935d6`; source changes below are uncommitted. |
| Working source revision | `0.4.1-rc.261222.2` |
| Opt-in response marker | `X-SwagWAF-Build: v0.4.1-rc.261222.2`; absent from iRule-generated 429 replies. It is an identifier, not authentication. |
| Working source SHA-256 | `4fc38aa052e666079eb436cbad95a4145452f4c2f28d14520447542cc502abbb` for the working `src/iRule-SwagWAF.tcl`; this is not yet a committed Git-blob hash. |
| Local tests | 96 discovered, 91 passed, zero failed, five device cases skipped; exit 0. These use local Tcl stubs and mocks. |
| Frozen source commit and publication | **BLOCKED:** owner review, a commit, post-commit hash and test confirmation, and separate push approval are required. Do not deploy the uncommitted tree. |
| Device and independent release review | **BLOCKED:** exact committed source, reviewer, target compile, production scope and device evidence are not established. |

The prior candidate `d779583b1a1e659fcbfe38b450842675555908ae` has different source bytes, marker and hash. ADM01's previously observed anonymous IIS-backed HTTP 200 confirms connectivity, not this source identity. ADM01 owns its deployment helper, Windows snapshot investigation and device coordination.

## Approved behavior and limits

The owner approved a string inventory of at most 32 partition-qualified VIPs and a blocked-retry scan interval of at least five seconds per client/VIP. A block-creation path scans immediately. The implementation uses `/Common/dg_swagwaf_block_participants`; see the [synthetic example and name restrictions](../../../examples/data-groups/README.md#bounded-cross-vip-discovery). It validates the group before using any of its entries, uses non-touching block lookups, and preserves existing index processing and fixed local expiry. The effective `WARN_ONLY`, `LOCAL_ONLY` or `GLOBAL` preference and action remain in the overlap event. `WARN_ONLY` is the owner's selected canary policy.

Missing, empty, wrong-type, malformed, unreadable, changing or oversized inventory produces no partial participant scan and emits `DISCOVERY_INCOMPLETE` at most once per detecting VIP per 60 seconds. Existing indexed blocks may still produce warnings. An omitted VIP, unavailable table state or a block that expires between reads cannot be reliably discovered by this mechanism. A remaining-time recheck narrows, but cannot eliminate, the race between a peer block expiring and warning or global activation. Concurrent creation paths may each scan, and a same-size inventory change during iteration may not be detected; coordinate inventory changes and validate these cases on the target. No traffic is sent to another VIP by discovery. Local tests cannot establish BIG-IP command support, atomicity, performance, HA mirroring or runtime semantics.

## Executable tester and owner checklist

This is a production-canary handback, not permission to query, change or test a device. Stop and mark **BLOCKED** if a prerequisite is unavailable. The owner selected direct production-canary testing; separate dark-launch or QA stages are not prerequisites.

1. **Freeze and transfer.** After owner review, commit the source and tests; record the exact commit, verify its source blob SHA-256 against the tested working file, rerun the full suite, and obtain separate push authorization. ADM01 fetches that exact commit and independently verifies its source bytes, revision and marker. Until all identity fields are supplied and agree, no device operation is authorized by this checklist.
2. **Run offline regression.** From the frozen checkout on macOS, with device-test switches unset, run:

   ```sh
   env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
   ```

   On Windows use the locally installed Python and registered PyST runtime with those device switches unset. Record command, versions, commit, source hash, discovered IDs, pass/fail/skip counts and exit status. Do not weaken the snapshot privacy assertion; report Windows effective-ACL evidence separately.
3. **Approve one complete scope.** The owner and F5 operator record the production change, exact HA pair, versions, canary VIPs A and B and pools, control VIP, approved source, maximum request count, test window, expected SIEM observations, stop limits, rollback owner and temporary access cleanup. Confirm both VIPs run the exact candidate once and have `WARN_ONLY`. Snapshot original ordered attachments, exact rule source, settings and full participant group or confirmed absence; inventory every consumer because the participant group is shared. Preview and approve the full diff and restore procedure before any write. Do not use the example updater as an established production-safe deployment path.
4. **Install and verify identity.** ADM01's approved deployment lane saves and compiles the candidate, applies only the approved fixture, and reads back the exact rule, ordered attachment, full group and effective settings on both HA members. Configure marker opt-in only on approved canary VIPs. A single anonymous `GET /` against each approved endpoint must return 200 and exactly one expected build marker. Confirm the control VIP is unchanged. If identity, attachment, readback or HA state differs, stop and roll back.
5. **Verify untouched pre-existing block.** For the approved synthetic client only, configure and read back `max_requests=1`, `window_ms=10000`, `violation_threshold=2`, `violation_window_seconds=60`, `block_seconds=15`, `settings_cache_ms=1000`, `cross_vip_action=WARN_ONLY` and both qualified VIP names in the participant group. After propagation, send three prompt anonymous root requests to A within the rate window: expect 200, 429 rate-limited, 429 blocked. Do **not** retry A. Promptly send the same three requests to B: expect 200, 429, 429 and a `MULTI_VIP_BLOCK_WARNING` identifying A, B and the same resolved client, with `preference=WARN_ONLY` and `action=warn_only`. Both block responses' JSON `retry_after` must equal `Retry-After`. Capture times, response headers, device events and actual SIEM receipt; a 200 marker alone is not enforcement evidence. If timing or initial state is uncertain, mark the case BLOCKED.

   ```sh
   curl --silent --show-error --dump-header - "$CANARY_A_URL/?swagwaf_case=a1"
   curl --silent --show-error --dump-header - "$CANARY_A_URL/?swagwaf_case=a2"
   curl --silent --show-error --dump-header - "$CANARY_A_URL/?swagwaf_case=a3"
   curl --silent --show-error --dump-header - "$CANARY_B_URL/?swagwaf_case=b1"
   curl --silent --show-error --dump-header - "$CANARY_B_URL/?swagwaf_case=b2"
   curl --silent --show-error --dump-header - "$CANARY_B_URL/?swagwaf_case=b3"
   ```

   Use approved TLS trust and do not put credentials in the commands. A single B retry around five seconds after B's block must show a smaller positive remaining value. After its original 15-second block and 10-second rate window plus measured uncertainty, a clean B request should return 200. Neither retry may extend the original block. If adequate timing evidence is unavailable, mark expiry BLOCKED rather than infer it.
6. **Exercise exceptional cases only within separately approved scope.** The device handoff specifies invalid and oversized groups, read errors, five-second retry throttling, `LOCAL_ONLY`, `GLOBAL`, concurrency, HA and SIEM tests. Changing the shared group or enabling `GLOBAL` can affect other VIPs; do not perform these cases without explicit scope, inventory and rollback authorization. Missing authorization is BLOCKED, not PASS.
7. **Rollback and return.** The rollback owner restores the recorded rule source, attachment order and exact group/settings contents or absence, verifies both HA members and control/canary health, and removes only approved fixtures and temporary privileges. Runtime counters are not restored by configuration snapshots; do not clear unrelated state. Return a per-case **PASS / FAIL / BLOCKED** table with commit, hash, marker, software version, inputs, expected and actual outcomes, timestamps, restricted evidence references, independent review findings, Windows result, rollback and cleanup. Stop immediately for unexpected control changes, double enforcement, lost correlation, unsafe behavior or an ambiguous write; reconcile readback rather than retrying through another transport.

## Remaining release gates and estimate

Reset and control remain unimplemented pending owner/security approval of the [proposed bridge, scope and authorization contract](../261222-MAC09-Candidate/README.md#recommended-reset-and-control-contract). Notifications remain in v0.4.1 but are unimplemented pending SIEM/operations and security approval of the [proposed delivery contract](../261222-MAC09-Candidate/README.md#recommended-notification-contract). The Windows snapshot failure and effective ACL, deployment-lane pre-write guard, exact-source independent review, target compile/runtime/HA, SIEM receipt, rollback, AS-BUILT completion and owner-approved visual remain open. No device action has been performed by MAC09.

Planning estimate only: roughly **52–126 active engineering hours**, excluding waiting for decisions, approvals, scheduling and external device execution. This combines an uncertain 20–50 hours for approved control/reset implementation, 12–30 for notifications, 12–30 for integration and independent review, and 8–16 for packaging and evidence reconciliation. These are low-confidence ranges, not completion commitments; architecture decisions or target findings can materially change them.
