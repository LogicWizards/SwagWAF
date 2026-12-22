# MAC-09: anonymous canary and finite release closeout

```text
# --------------------------------------------------------------------------
# NOTES:    261221-ADM01-Anonymous-Canary-Handback/README.md
# ABSTRACT: Remove application login from the test critical path and freeze delivery.
# CREATED:  261221 BY: Joe Negron - LogicWizards
# STATUS:   DELIVERY DIRECTION; DEVICE OPERATIONS REQUIRE SCOPED AUTHORIZATION
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current state | [STATE.md](../../STATE.md) |
| Earlier delivery direction | [Accelerated handback](../261219-ADM01-Accelerated-Handback/README.md) |
| Evidence and limits | [TESTING.md](TESTING.md) |
| Acceptance gates | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| Device procedure | [Device checklist](../../../docs/testing-v04-device.md) |

## What changed

The owner removed SwagWAF from the dedicated test VIP and protected-application login still failed. Treat that login issue as independent of the iRule attachment; do not make fixing Windows authentication, LDAP, service principal names or certificate configuration a prerequisite for HTTP-level SwagWAF testing.

The existing anonymous IIS root works through the VIP. Direct and VIP GETs returned HTTP 200 with 5,023 bytes. A subsequent VIP GET returned 200 with the expected security response headers; the latest collector snapshot again listed the SwagWAF attachment. No additional backend or IIS authentication change is needed for this baseline. Restricted operational evidence stays outside this repository.

This is not final-candidate validation: the earlier collected source matched an uncommitted experimental copy, not the MAC-09 delivery. Generic security headers do not identify a build.

## Execute this bounded closeout

1. **Freeze one candidate.** Reconcile the current delivery with the previous review, complete remaining in-scope release work, and return one commit, source SHA-256, version, offline results and limitations. Do not copy the ADM01 experiment into the release implicitly. Do not reopen `WARN_ONLY`, the already selected cross-VIP warning behavior.
2. **Add a small, non-secret build marker.** Provide a response header such as `X-SwagWAF-Build: v0.4.1-qa-261221-7e92b4` on the isolated canary only. Bind that literal to the frozen commit/source hash in the handback. Reuse an existing diagnostic hook if available; otherwise keep this a minimal explicit canary-only addition, not a new diagnostics framework or shared-default change. Replace a same-name backend header so the result is unambiguous. The marker is identification, not authentication or a secret bypass; it must not expose internal names, credentials or control access. Document removal/disablement before wider promotion and include the marker change in the tested artifact identity.
3. **Return one reproducible tester package.** Include exact attachment and readback instructions, bounded test commands, expected statuses and retry values, request/log correlation, data-group names/types/fixtures and inheritance expectations, stop conditions, rollback and cleanup. State who executes each device operation. Missing data groups must not be described as automatically created by the iRule. Keep changes isolated from shared production policy.
4. **Use the anonymous path for approved tests.** First prove the build marker and normal response; then run the separately authorized rate, block, remaining-time and expiry cases with correlated device logs. Validate shared defaults and per-VIP overrides with explicit fixtures. Cross-VIP warning behavior needs two isolated VIPs; one working endpoint cannot establish it. Do not wait for protected-application login to proceed with unrelated checks.
5. **Close remaining scope explicitly.** For scoped reset/control, notifications, pre-existing-block discovery and every other open acceptance item, return either implementation plus evidence, or a specific blocker with an owner and required action. Existing owner-approved deferrals stay deferred; any new deferral requires owner approval. Do not add new integrations or allow documentation housekeeping to displace release blockers.
6. **Hand back one decision-ready result.** Return a compact PASS/FAIL/BLOCKED table, exact candidate identity, remaining owner actions, rollback readiness and a realistic completion estimate. No repeated broad discovery or new architecture cycle. Report a newly discovered blocker promptly and precisely rather than silently extending the work.

## Boundaries

The test VIP resides on a production cluster, not a QA appliance. Existing baseline success does not authorize bursts, synthetic attack payloads, data-group mutation, HA sync, additional VIPs or production promotion. Coordinate the remaining active-test scope and security monitoring once, up front. The build marker proves only the selected execution path/build mapping, not correct enforcement, backend headers or log delivery.
