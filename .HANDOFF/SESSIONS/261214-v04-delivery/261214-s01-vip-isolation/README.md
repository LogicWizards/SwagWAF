# Session: v0.4.x VIP isolation checkpoint

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline VIP-isolation slice, test evidence, and remaining gates.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

The owner needs a QA candidate urgently, but cannot authorize this agent to
execute code on the F5 appliances. Device testing is a separate handoff.
This checkpoint is not a complete v0.4 feature or a deployment approval.

## Background

The owner approved a cold start for per-VIP state: do not copy or delete
legacy shared state. Previously blocked sources can reach the new candidate
until its own controls block them. No co-attachment or device change is implied.

## Assessment

The iRule uses a v0.4-owned namespace and a VIP/source tuple for rate,
violation, and block state. Four focused local Tcl-stub tests cover rate
isolation, injection-block isolation, violation isolation, and legacy-block
preservation. The first two reproducing tests failed on the old source before
the change and passed afterward.

The complete offline PyST run used Python 3.14.3 and PyST 0.1.4: 14 tests
discovered, nine passed, zero failed or errored, five device tests skipped,
exit status 0. The exact local command and test IDs are retained in the session
workspace. The offline stubs do not prove BIG-IP compilation, partition naming,
actual table behavior, expiry, concurrency, or HA. No independent review or
device test has been completed.

The [acceptance matrix](../../../ACCEPTANCE-v0.4.x.md) records remaining work.
In particular, shared-egress observation, policy settings, proxy identity,
operational controls, timers, and bot throttling are not complete. Same-millisecond
timestamp-key collisions remain a documented source-level risk.

## Recommendation

Continue the next approved vertical slice without inventing policy or assuming
that Cloudflare authenticates a forwarded identity. Before device work, obtain
the required target, source, window, SIEM markers, and authorization. A separate
agent must validate the exact candidate and provide compilation, behavior,
backend, SIEM, HA, rollback, and performance evidence as applicable.
