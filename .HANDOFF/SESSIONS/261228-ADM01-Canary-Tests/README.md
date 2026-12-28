# ADM01 self-canary test strengthening

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Owner-requested bounded tests using our existing IIS-backed canary.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Complete setup, cases, observations and cleanup | [Tests README](../../../tests/README.md) |
| Validation and live preflight result | [TESTING.md](TESTING.md) |
| Live cases | [test_post_deploy.py](../../../tests/python/test_post_deploy.py) |
| Offline regression of the test client | [test_post_deploy_client.py](../../../tests/python/test_post_deploy_client.py) |
| Original exact-candidate Windows run | [Prior regression](../261228-ADM01-Windows-Regression/TESTING.md) |
| Frozen source and complete acceptance boundaries | [MAC09 bootstrap](../261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |

## Situation and background

The owner requested: "write the tests - using ourselves as the canary, as we did prevoiusly". Reused the existing dedicated production-cluster VIP backed by this host's anonymous IIS root. Did not invent a chat-completions backend, relax protected-app authentication, create another site, or use another source as the canary.

The five old integration tests excluded only selected failure statuses and assumed `/v1/chat/completions`; they did not prove forwarded aliases or LOW logging. This change replaces those weak checks, not the candidate iRule. Original Windows candidate QA evidence remains frozen; these intentionally changed tests are a separate work package.

## Assessment

- **Offline client validation PASS:** 13 tests passed, zero failed; all five live cases also passed inside the explicitly simulated transport/evidence fixture. This is not live appliance acceptance.
- **Actual self-canary preflight BLOCKED:** one TLS-verified anonymous GET at 08:38:10 UTC returned 200 but no `X-SwagWAF-Build`. The strict baseline raised an error and no test bodies or payloads ran. No second request or automatic retry was made.
- **Existing collector cache:** the known canary's attached rule lacks marker code, while the per-VIP `canary_build_header` record is already `1`. Its cached source differs from the tested candidate. This is cache evidence, not fresh device readback; it supports reconciling the deployed source rather than repeatedly toggling the group record. Restricted identifiers and raw cache evidence remain outside Git.
- **Request safety:** exact anonymous response/build checks, no redirects/proxy/retries, six-request cap, ten-second timeout, bounded response/evidence input, random correlation markers and stop-after-failure. HIGH remains last; no runtime-state reset is attempted.
- **Proof, not HTTP-only claims:** XFF requires three actual backend aliases; LOW requires a matching received SIEM event. Absent evidence/fixtures is explicitly BLOCKED rather than a pass.

## Recommendation and handback

1. Reconcile/deploy the frozen source through the approved operator lane: source commit `a57b50b61f6688ea22a5c69f296c641a0f3b7228`, committed iRule SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`, expected marker `v0.4.1-rc.261224.1`. Preview and preserve the original source/attachments/group contents and use the existing complete canary recovery checklist. This test-writing task performed no deployment, save or sync.
2. Verify exact source/readback and rerun clean-only preflight. The marker record alone cannot enable code absent from the source; a marker is not a substitute for source readback.
3. Establish the normal anonymous-root POST contract, approved LOW/MEDIUM fixtures and backend/SIEM observation exports. Then run the five-case class once within the approved self-canary window. Keep protected-app login and AD/LDAP out of this path.
4. Keep the separate Windows snapshot failure, scoped control/reset, notification, HA/concurrency, visual and release gates visible. Tests do not implement those features or make release acceptance green. Local dashboard work can remain separately scoped.

Work is local on `bugfix/261228-canary-tests`, including the preserved uncommitted Windows QA documentation from the preceding review. No commit, push or merge was performed; owner review remains required.
