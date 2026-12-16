# SwagWAF v0.4.1 Acceptance Evidence

```text
# --------------------------------------------------------------------------
# NOTES:    ACCEPTANCE-v0.4.x.md
# --------------------------------------------------------------------------
# ABSTRACT: Current acceptance-to-test and evidence status for v0.4.1.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

The [v0.4.x spec](SPEC-v0.4.x.md) is authoritative. This is a partial
development checkpoint, not a QA or release approval. Local Tcl stubs do not
prove BIG-IP compilation, table semantics, timing, concurrency, or HA behavior.
See the [device test handoff](../docs/testing-v04-device.md) for prospective
test procedures and pass/fail evidence.

| Criterion | Current test/evidence | Status |
|---|---|---|
| Acceptance-Criterion-01 [AC-01] (baseline and migration) | `test_legacy_blocks_are_not_migrated_or_deleted` | Partial: remaining baseline cases and device migration are unverified |
| Acceptance-Criterion-02 [AC-02] (settings inheritance) | None | Pending |
| Acceptance-Criterion-03 [AC-03] (VIP isolation) | [VIP isolation tests](../tests/python/test_irule_vip_isolation.py) | Partial: local stubs only; device partition identity, concurrency, and HA unverified |
| Acceptance-Criterion-04 [AC-04] (source modes) | [Local exception tests](../tests/python/test_irule_vip_isolation.py) | Partial: rate-observe only; device semantics unverified |
| Acceptance-Criterion-05 [AC-05] (shared egress) | Synthetic parser and local observe/payload/precedence/invalid/block tests | Partial: stubs only; overlap, diagnostic timing and device behavior unverified |
| Acceptance-Criterion-06 [AC-06] (trusted identity) | Local forwarded-XFF and peer-fallback stubs | Partial: forwarded claims are explicitly unverified; authenticated proxy identity remains pending |
| Acceptance-Criterion-07 [AC-07] (backend aliases) | Local XFF/X-Custom-XFF matching and duplicate-header stubs | Partial: device/backend capture and other header precedence remain pending |
| Acceptance-Criterion-08 [AC-08] (scoped unblock) | None | Pending |
| Acceptance-Criterion-09 [AC-09] (scoped reset) | None | Pending |
| Acceptance-Criterion-10 [AC-10] (control security) | None | Pending |
| Acceptance-Criterion-11 [AC-11] (data-group operations) | Existing parser tests only | Partial: snapshot, copy, readback, and transport behavior unverified |
| Acceptance-Criterion-12 [AC-12] (policy freshness) | Local exception expiry and cache refresh tests | Partial: actual propagation, keep-alive and HTTP/2 unverified |
| Acceptance-Criterion-13 [AC-13] (event provenance) | None for the new contract | Pending |
| Acceptance-Criterion-14 [AC-14] (device validation) | None | Pending: compile, expiry, HA, mirroring, and rollback |
| Acceptance-Criterion-15 [AC-15] (performance budget) | None | Deferred by owner: numerical budget and load/stress measurement remain required before completion |
| Acceptance-Criterion-16 [AC-16] (complete PyST suite) | Offline PyST run | Incomplete: device tests were skipped |
| Acceptance-Criterion-17 [AC-17] (visual and runbook) | None | Pending |
| Acceptance-Criterion-18 [AC-18] (timer behavior) | None for approved behavior | Pending: timer policy and concurrency evidence |
| Acceptance-Criterion-19 [AC-19] (notification behavior) | None | Pending: architecture and tests |
| Acceptance-Criterion-20 [AC-20] (dark launch and canaries) | None | Pending: deployment and rollback evidence |
| Acceptance-Criterion-21 [AC-21] (short throttle) | None | Pending |

The candidate counts same-millisecond requests rather than overwriting them;
local stubs pass, but device behavior and performance are unverified. Known
risks include the non-atomic count-then-increment sequence, renewing violation
windows, and block-creation paths that can replace an existing block.
Shared-egress observe behavior is implemented in the candidate
and tested with local stubs only; BIG-IP compile and runtime behavior remain
unverified.
The existing example `update-dg.py` disables TLS verification and performs
replacement without preview or backup; it does not satisfy the approved
deployment-control contract.

**261215 correction:** the confirmed Cloudflare input is `X-Client-IP`, not
the earlier presumed `True-Client-IP`. At reviewed commit `4683fb2`, the
candidate selects XFF or the peer and keeps peer-keyed enforcement. It does
not implement the confirmed input or resolved-client enforcement. The owner's
Decision-36 in [DESIGN](DESIGN.md#decision-36-trusted-proxy-client-resolution-supersedes-d-34-in-part)
supersedes the earlier direction: trusted proxies supply the configured input;
throttle the resolved client, not the proxy collectively. Direct/untrusted
traffic uses the peer. Proxy membership is not a blanket bypass.

Independent reproduction at `4683fb2`: 28 passed, five device tests skipped.
Eight additional offline probes yielded six passes and two expected failures
(missing settings inheritance and the then-presumed True-Client-IP input).
The historical header probe is not a new X-Client-IP runtime test. No device,
backend or SIEM integration evidence was obtained.

For Acceptance-Criterion-06 [AC-06] (trusted client identity) and
Acceptance-Criterion-07 [AC-07] (backend aliases), add tests for the confirmed
input, direct spoof rejection for selection, duplicate/malformed/missing peer
fallback, changing clients on one proxy connection, and consistent backend
aliases/logging/enforcement. Verify independent client rate/block state behind
one proxy, no inherited proxy-wide bypass, and no cross-VIP state leakage.
Acceptance and production approval are not waived. Independent device and
end-to-end testing returns to the acceptance agent after implementation.
