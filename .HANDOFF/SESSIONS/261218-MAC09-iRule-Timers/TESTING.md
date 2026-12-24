# MAC-09 iRule timer correction: test record

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261218-MAC09-iRule-Timers/TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Focused local regression evidence for iRule timer changes.
# CREATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261219 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## 261219 pre-wrap regression

The full local suite ran in the authorized `BASHER` terminal with `python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner`: **81 discovered, 76 passed, zero failed, five post-deploy tests skipped; exit 0**. The iRule SHA-256 before and after this rerun was `49b8b18f40d87db9f71522a3e3b8175535986f438ee58ef0102591a263747985`. The skipped tests require a separately approved device target. This confirms local stub and mock behavior only, not BIG-IP compilation, concurrency, HA, performance, SIEM delivery or final acceptance.

## Cross-VIP preference regression

The full local suite ran in the authorized `BASHER` terminal with `python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner`: **81 discovered, 76 passed, zero failed, five post-deploy tests skipped**. The iRule SHA-256 after this run was `49b8b18f40d87db9f71522a3e3b8175535986f438ee58ef0102591a263747985`. The 57 iRule Tcl-stub tests cover setting inheritance and rejection, the three preferences, overlapping-block activation, destination override, fixed global expiry and trusted-source and rate-observe exceptions. The warning reviewer found no new high-confidence defects, but confirmed untouched pre-existing blocks may delay activation. Device compilation, concurrency, HA, performance and SIEM delivery remain unverified.

## Cross-VIP warning regression

The full local suite was rerun in the authorized `BASHER` terminal with `python /Users/jnegron9/DATA/miners/ipscan/pyst.py -v --no-spinner`: **76 discovered, 71 passed, zero failed, five post-deploy tests skipped**. The iRule SHA-256 after this run was `f11a9c669d24049d50a3029f973d2c3ea4f92f1b84934b8bed97abd954bb320e`. This includes 52 iRule Tcl-stub tests covering overlapping blocks, different clients, cleared state, existing-block retries, warning throttling and both payload paths. The stubs do not verify BIG-IP compilation, concurrency, state mirroring, log delivery or performance.

## Focused regression

From the repository root in the previously authorized `BASHER` terminal:

```text
python /Users/jnegron9/DATA/miners/ipscan/pyst.py irule
```

Result: **46 tests passed, zero failed, zero skipped**. This run includes checks that fixed violation windows expire from the first rate or payload violation, that block retries do not renew expiry, and that rate-limit and block retry intervals match the JSON body and `Retry-After` header.

The full offline suite was also run in `BASHER` with:

```text
python /Users/jnegron9/DATA/miners/ipscan/pyst.py -v --no-spinner
```

Result: **70 discovered, 65 passed, zero failed, five skipped; exit 0**. All five skips are post-deploy cases requiring an approved QA target. The test uses local Tcl stubs, not BIG-IP. The existing verify-only compile result and earlier Windows regression apply to the preceding `85b1c35` source; neither validates this working-tree change. No device tests were run. Windows snapshot ACL validation remains with the Windows agents, per owner direction.
