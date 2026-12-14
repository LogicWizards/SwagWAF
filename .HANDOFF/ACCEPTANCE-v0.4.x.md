# SwagWAF v0.4.x Acceptance Evidence

```text
# --------------------------------------------------------------------------
# NOTES:    ACCEPTANCE-v0.4.x.md
# --------------------------------------------------------------------------
# ABSTRACT: Current acceptance-to-test and evidence status for v0.4.x.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.1.0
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
| Acceptance-Criterion-04 [AC-04] (source modes) | None | Pending |
| Acceptance-Criterion-05 [AC-05] (shared egress) | Synthetic exception example parses | Partial: runtime policy is not implemented |
| Acceptance-Criterion-06 [AC-06] (trusted identity) | None | Pending |
| Acceptance-Criterion-07 [AC-07] (backend aliases) | None | Pending |
| Acceptance-Criterion-08 [AC-08] (scoped unblock) | None | Pending |
| Acceptance-Criterion-09 [AC-09] (scoped reset) | None | Pending |
| Acceptance-Criterion-10 [AC-10] (control security) | None | Pending |
| Acceptance-Criterion-11 [AC-11] (data-group operations) | Existing parser tests only | Partial: snapshot, copy, readback, and transport behavior unverified |
| Acceptance-Criterion-12 [AC-12] (policy freshness) | None | Pending |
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
Shared-egress observe behavior is approved in design but not yet implemented.
The existing example `update-dg.py` disables TLS verification and performs
replacement without preview or backup; it does not satisfy the approved
deployment-control contract.
