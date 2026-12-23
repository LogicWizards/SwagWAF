# SwagWAF v0.4.1 draft: session tests

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/SESSIONS/261216-v041-delivery-continuation/TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Offline regression results, data-group test boundary and open gates.
# CREATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# STAGE:    REVIEW
# --------------------------------------------------------------------------
```

**Wrap run, working tree based on `9a02e6e`:** 65 discovered, 60 passed, 0 failed, 5 device tests skipped, exit 0. This repeated the 261217 01:49:06 UTC totals. No device was contacted. This is not a final-candidate or integration pass.

## Reproduce offline

Use the registered working PyST runtime from the [delivery toolchain](../../PROTOCOL.md#delivery-agent-toolchain). From the repository root, with `PYST_PY` pointing to that script, the local `swag-test` helper runs the equivalent of:

```bash
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE \
  PYTHONDONTWRITEBYTECODE=1 python3 "$PYST_PY" tests
```

| Scope | Result | Evidence boundary |
|---|---:|---|
| [iRule isolation](../../../tests/python/test_irule_vip_isolation.py) | 41 passed | Local Tcl stubs; see [IPv6 before and after](README.md#261216-ipv6-state-identity). |
| [Data-group updater](../../../tests/python/test_update_dg.py) | 19 passed | Six parser cases and 13 validation/reconciliation cases. |
| [Post-deploy](../../../tests/python/test_post_deploy.py) | 5 skipped | Target intentionally unset; no live evidence. |

The earlier restricted log `swagwaf-test-kTLGwCYG` covers the **52-test baseline** (47 passes, five skips), not the later 65-test run.

## How the BIG-IP stand-in works

`SafeApplyTests.run_main` calls the [real updater](../../../examples/data-groups/update-dg.py) with a temporary configuration and snapshot directory. `unittest.mock.patch.object` replaces only the module's `rest` callable for that run. An injected prompt returns a synthetic sentinel, and the test checks that it does not appear in captured output. No HTTP server or appliance emulator runs.

| Scenario | Observed calls to `FakeBigIP` | Assertion |
|---|---|---|
| Preview or already equal | GET | No write or snapshot. |
| Existing group differs | GET, PUT, GET, GET | Snapshot contains the old records with mode 0600. The fake stores submitted records in memory for readback and supplies synthetic sync status. |
| Missing group | GET 404, POST, GET, GET | One create, no snapshot. |
| Timeout or HTTP 503 on update | GET, PUT | Ambiguous outcome, exit 2; no retry. |
| Successful response without applying records | GET, PUT, GET | Old records remain; comparison fails with exit 3. |
| Changes pending | GET, PUT, GET, GET | Readback matches; sync unverified, exit 4. |

The fake records method and path; it does not validate the entire write endpoint or payload contract. A separate session-only mutation check caught eight deliberate changes: writing in preview, skipping the snapshot, misclassifying 5xx, missing a no-op, omitting IP normalization, skipping readback comparison, skipping sync verification and accepting the wrong type. The unmodified copy passed. This check is not part of the 65 tests.

## Limits and handback

The network transport, authentication, TLS handshake, real response shape, HA sync and device repeatability remain unverified. `copy-dg` is not implemented. The FAQ reflow checks disagreed about one paragraph; no automatic rewrite was applied. Actual preview and visual approval remain open.

Follow the [21-criterion matrix](../../ACCEPTANCE-v0.4.x.md) and [tester checklist](../../../docs/testing-v04-device.md). Complete the missing work and owner decisions, rerun against the exact candidate, obtain independent review and record tester receipt. The AS-BUILT checklist is unexecuted. Skips do not authorize testing or deployment.
