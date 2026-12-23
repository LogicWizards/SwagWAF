# SwagWAF v0.4.1 early QA handoff

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261217-v041-qa-preflight/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Development-snapshot QA preflight and tester return template.
# CREATED:  261217 BY: Joe Negron - LogicWizards
# UPDATED:  261217 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# STAGE:    REVIEW
# --------------------------------------------------------------------------
```

## Situation

The owner may hand a development snapshot to a separately authorized QA agent for early feedback while implementation continues. This is not a code-complete final handback, device authorization, deployment approval or acceptance.

| Item | Snapshot |
|---|---|
| Branch | `feature/v0.4-policy-control` |
| Source commit | `d22211639d9d68650c79d38c93ea07fdb1658fcf` |
| iRule source SHA-256 | `307fcfd837819534a92a0cb2cf38c21b3675ecf0f55fd58cf8b82df03a5282e5` |
| Local source check | The committed source and local iRule matched this digest when this handoff was prepared. |
| Final status | Not code-complete, independently reviewed, compiled on BIG-IP or accepted. |

The tester must read back the source commit and digest. A later documentation-only handoff commit does not change this source identity; any changed source requires a new identity and matching evidence.

## Background and evidence

The [prior test record](../261216-v041-delivery-continuation/TESTING.md) reports 65 discovered, 60 passed and five device tests skipped on a working tree based on `9a02e6e`. It is not a final-candidate integration pass. Of the 60 passes, 41 used Tcl stubs and 19 covered parsing and mocked data-group reconciliation. The REST stand-in is in-memory; it does not exercise HTTP transport, TLS, actual device response shapes or HA sync. Tcl stubs do not prove BIG-IP compile, event scheduling, HTTP/2 stream isolation or table semantics.

An editor diagnostic flagged `dict`; compatibility with the actual BIG-IP version is unknown. The Tcl-LSP Event Orchestrator is a possible future offline tool, not an evaluated dependency or a substitute for device evidence.

## Assessment and authorized scope

1. **Offline tests:** use the [project test instructions](../../../tests/README.md) and registered PyST runtime. Keep device-test switches unset unless a separately approved device test is intended. Record the interpreter and runner versions, exact command, candidate identity, discovered tests, pass/fail/error/skip counts and exit status. A skipped device test is not a pass.
2. **Optional compile preflight:** only a separately authorized tester may access a device. First confirm the target, software version, approved operations and window, isolated object, HA/config-sync impact, rollback, cleanup and evidence location. Saving an iRule may mutate shared configuration; a standby node or partition alone is not isolation. Do not attach a rule to a VIP or alter data groups for compile-only testing. Record the exact source, result, diagnostics, readback and cleanup. If authorization or isolation is unclear, stop and mark **BLOCKED**.
3. **Further device or security tests:** require their own approved scope and prerequisites in the [device plan](../../../docs/testing-v04-device.md). Test-01's full pass criteria include control-VIP and attachment evidence; a compile-only success does not by itself pass Test-01 or any acceptance criterion.

For target testing, preserve the [AS-BUILT checklist and 22 device cases](../../../docs/testing-v04-device.md#as-built-checklist), [acceptance matrix](../../ACCEPTANCE-v0.4.x.md) and separately approved rollback and cleanup requirements. Do not infer backend headers, SIEM receipt, HA behavior, performance or HTTP/2 isolation from a successful compile or HTTP status.

## Tester return template

Copy this section to the tester's session `TESTING.md`. Use restricted evidence references, not credentials, customer addresses, hostnames or raw logs. Record actual results only; leave an unperformed or unauthorized case **NOT-RUN** or **BLOCKED**.

```text
Tester / date and time:
Scope and authorization reference:
Branch / source commit:
iRule SHA-256 / tester readback:
Target software version / restricted target reference:
Runner and interpreter versions:
Command or approved operation / restricted evidence reference:
Discovered / passed / failed / errors / skipped / exit status:

Case ID:
Candidate and test time:
Inputs and prerequisites:
Expected:
Observed:
Verdict: PASS / FAIL / BLOCKED / NOT-RUN
Restricted evidence reference / blocker:

Compile diagnostics and readback:
HA and configuration-sync impact:
Rollback and cleanup performed / verified, or not applicable / blocked:
Deviations and unresolved questions:
Tester receipt and owner disposition:
```

Repeat the case fields for each test. Summary counts supplement, not replace, per-case evidence. The owner and implementer reconcile feedback against the acceptance matrix; incomplete cases remain open.

## Recommendation

The owner requested a wrap and commit of this handoff. Push and tester authorization remain separate; no tester receipt or device work is recorded. After publication, the authorized tester can return results using the template above. Final review, approved visuals, AS-BUILT execution, HA, rollback and performance remain open. The [session test record](TESTING.md) records documentation verification only.
