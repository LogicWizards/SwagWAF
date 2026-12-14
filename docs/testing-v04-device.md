# SwagWAF v0.4.x Device Test Handoff

```text
# --------------------------------------------------------------------------
# NOTES:    testing-v04-device.md
# --------------------------------------------------------------------------
# ABSTRACT: Authorized QA test prerequisites, pass/fail criteria, and evidence.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.1.0
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Status and authorization

This is a test handoff, not permission to query, deploy, or test a device.
The v0.4.x candidate is **not code-complete**. Do not execute a test whose
feature, policy choice, instrumentation, or approval is missing; mark it
**BLOCKED**, not passed.

The owner cannot authorize the Mac agent to execute code on F5 appliances.
The separately authorized device tester must confirm the target, source,
test window, approvals, and SIEM markers before any device query, mutation,
or security test. An environment variable is not approval.

Before any mutation, agree on the exact candidate source and its SHA-256,
version-named iRule, isolated QA VIP and pool, control VIP, approved source
addresses, rollback owner, test data, and stop conditions. Record existing
attachments and effective settings. Prepare and verify rollback first. Do not
co-attach two enforcing rules or change shared policy used by legacy VIPs.
Never put credentials, customer addresses, hostnames, or raw logs in this
repository or chat. Store operational evidence in an approved restricted
location.

The existing example `update-dg.py` disables TLS verification and performs
replacement without preview or backup; do not treat it as the approved
deployment workflow. For data-group operations use supported, approved
interfaces and verify results. An ambiguous mutation must not be repeated
through another transport. Do not invent a stock REST or tmsh interface for
arbitrary iRule `table` state.

## Test evidence and verdicts

Each test record must include the candidate identity, target and source
references in restricted evidence, test time, inputs, expected outcome,
observed result, and **PASS**, **FAIL**, or **BLOCKED**. HTTP status alone
does not establish the backend header value, actual table state, SIEM receipt,
or correct expiry.

| Test | Pass criteria |
|---|---|
| Test-01 [AC-14, AC-20] Candidate identity and compile | The selected source is saved and compiles on the target; the deployment record ties its source SHA-256 to the version-named iRule and its readback. The control VIP and legacy attachment remain unchanged. |
| Test-02 [AC-01, AC-02] Settings and baseline | Confirm the effective fallback, shared, and VIP values by approved readback. Missing VIP settings inherit; explicit overrides affect only the selected VIP. Existing deployment tuning is not silently replaced by product fallbacks. |
| Test-03 [AC-03] VIP isolation and cold start | The same approved peer on two VIPs has separate rate, violation, and block outcomes. State created on one does not block the other. Legacy IP-only state is neither copied nor deleted. Verify partition-qualified VIP identity. |
| Test-04 [AC-04, AC-05] Shared egress | For a valid temporary exception, rate-threshold crossings produce the expected would-throttle/would-block events without rate-blocking that shared source. A comparable non-exempt source still enforces normally. Verify actual peer identity and both VIP scopes. |
| Test-05 [AC-05] Payload rejection | Authorized synthetic offending requests from a shared source are rejected and logged. Injection escalation records would-block rather than creating a source-wide block; a subsequent clean request from that source is not blocked by that escalation. Other sources retain their normal policy. |
| Test-06 [AC-02, AC-04] Missing, invalid, and expired exceptions | Missing and expired exceptions use normal applicable policy. A malformed matching record emits the approved bounded diagnostic and enforces per-source rate policy even when the global trusted-source bypass also matches. A valid VIP observe record takes precedence over that bypass. |
| Test-07 [AC-12] Cache and expiry | On an already-open connection, verify policy changes are reflected no later than 1,000 ms after the device applies them, on a subsequent request. Check exception expiry on every request: no cached exception applies after its expiry. Repeat for new and existing connections; document clocks, request timing, propagation, and measurement uncertainty. |
| Test-08 [AC-06] Identity | Direct spoofed forwarded headers do not change the enforcement identity. Exercise authenticated proxy cases only after the actual topology and trust contract are approved; otherwise mark those cases BLOCKED. IP ranges alone do not authenticate a Cloudflare zone. |
| Test-09 [AC-07] Backend headers | After aliases and trust policy are approved and implemented, independently capture backend values. Inbound duplicates must be replaced as specified; aliases must agree and IPv6 formatting must be valid. A response status is insufficient. |
| Test-10 [AC-08, AC-09, AC-10] Runtime control | After an authenticated, authorized, audited, replay-resistant bridge is approved, verify selected scope, omitted selectors, unauthorized/replayed requests, and preservation of unrelated state and data groups. No bridge or supported semantics means BLOCKED. |
| Test-11 [AC-11] Data-group operations | Preview and validate the desired state, snapshot the destination, obtain approval, apply once, read back and compare, and verify HA sync. Invalid input leaves the destination unchanged; an ambiguous outcome is investigated rather than retried through another transport. |
| Test-12 [AC-13] SIEM and backend evidence | Correlate approved unique test markers with actual SIEM receipt and expected event fields; verify backend headers independently. A local syslog emission is not proof of SIEM receipt or alerting. |
| Test-13 [AC-14, AC-18] Timers and concurrency | Verify repeated blocked lookups alone do not renew the current block, using device-side timing and the same verified source. Test concurrent requests and observed expiry against the subsequently approved timer contract. Fixed expiry and actual remaining-time responses are not yet approved. |
| Test-14 [AC-14, AC-20] HA and rollback | Verify actual configured mirroring and HA behavior, then restore the recorded attachment and policy state using the approved rollback. Read back the result and confirm the control VIP is unchanged. |
| Test-15 [AC-16] Required suite | Run the complete PyST suite for the exact candidate after approval. Record interpreter and PyST versions, command, discovered IDs, pass/fail/error/skip counts, and exit status. Required integration tests must run, not skip. |
| Test-16 [AC-21] Short throttle | After durations and responses are approved and implemented, verify threshold, short throttle, recovery, and shared-source exceptions; no blocking waits or honeypot routing. |

For Test-06, a numerical diagnostic rate bound still requires approval before an
exact pass/fail measurement. For Test-07, use supported observation that does
not alter the selected candidate, and record enough timing resolution and clock
uncertainty to substantiate the bound. If that evidence is unavailable, the
relevant assertion is BLOCKED. F5 propagation time before the device has
applied the change is separate from the 1,000 ms cache interval.
For Test-13, keep the verified source unchanged and exclude any concurrent
block-creation path when isolating the effect of blocked lookups.

## Deferred and remaining gates

Load and stress testing are deferred by the owner, not waived. A numerical
performance budget and measured latency, throughput, errors, and TMM impact
remain required before final completion. SMTP architecture and its tests,
the approved visual, independent review of the tested commit, and any other
unfulfilled [acceptance criteria](../.HANDOFF/ACCEPTANCE-v0.4.x.md) also remain
open.

macOS Keychain integration is a future backlog item, not a prerequisite for
this handoff. Local `tclsh` is separate from appliance authentication. Do not
collect or expose passwords through chat, logs, or command arguments.
