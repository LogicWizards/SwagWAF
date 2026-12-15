# Session: v0.4.x device-test handoff

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Approved exception-cache decisions and device-test handoff.
# CREATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

The owner plans for a separately authorized Windows agent to perform device
work. This Mac agent is not authorized to execute code on the F5 appliances.
No device was queried or changed in this session.

## Background

The owner approved valid per-VIP observe precedence over global trusted-source
bypass, enforced handling for malformed matching exceptions, and a
connection-local source-policy cache with an initial 1,000 ms maximum age.
Exception expiry must still be checked on every request.

## Assessment

A [device test handoff](../../../../docs/testing-v04-device.md) defines
prerequisites and prospective pass/fail evidence. The source-exception runtime
and cache are not yet implemented. Earlier offline results remain 12 passed and
five device tests skipped; no tests were rerun for this documentation-only
checkpoint. No independent review or device validation has occurred.

Load and stress testing are explicitly deferred by the owner, not waived. A
numerical performance budget and measured evidence remain required for final
completion. macOS Keychain integration is a separate future backlog item.

## Recommendation

Continue implementation only after resolving remaining behavior needed for
the next slice. The device tester must obtain target, source, window, SIEM
markers, and explicit authorization before any device or security test.
