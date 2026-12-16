# SwagWAF settings and identity implementation handback

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Partial local implementation and independent testing handback.
# CREATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

## Situation

**BLOCKED; not code-complete or approved for deployment.** The feature branch
is at commit `ebe23b22b7ac84dd7ff46aae91f63ddf914563a5` with uncommitted
source, tests and documentation. No commit, push, merge, device operation or
deployment occurred during this implementation checkpoint. A tester on
another machine cannot pull these uncommitted changes.

The [source](../../../src/iRule-SwagWAF.tcl) changed after the last recorded
hash and full test run. Recalculate its SHA-256 and rerun tests before transfer;
no hash here identifies a compiled or deployed iRule.

## Background

The [independent review](../261215-independent-review-handback/README.md)
required settings inheritance and the confirmed `X-Client-IP` proxy contract.
Before implementation, four new focused behavior tests failed against the
old source. The local candidate then implemented these slices incrementally.
The [spec](../../SPEC-v0.4.x.md) retains all 21 acceptance criteria.

## Assessment

- The candidate layers hardcoded settings, shared defaults and sparse VIP
  overrides, rejecting malformed configured settings. It retains existing
  state and uses the owner-approved configurable connection-local cache.
- Direct requests use the peer; a configured trusted proxy can supply a
  single validated `X-Client-IP`. The selected client drives local rate,
  violation, block and payload state. Three backend aliases are replaced,
  and the peer and identity provenance remain visible in events.
- Local stubs cover inheritance, cache refresh, invalid settings, peer
  fallback, distinct proxy clients, source exceptions, payload blocks and
  aliases. They do not prove BIG-IP syntax, IP/CIDR validation, timing,
  HTTP/2 stream isolation, actual backend headers, or SIEM receipt.
- The owner selected rejection for wrong-type or unreadable proxy groups.
  Two local regression tests failed before the subsequent implementation;
  that implementation has not yet been rerun or tested on a device.
- The proxy-bypass guard uses textual peer/client equality; equivalent IPv6
  spellings could defeat it. Resolve and test address equivalence before
  deployment. Existing IP test stubs accept some syntactically invalid
  addresses and do not simulate actual CIDR matching.
- Numeric maximums are not approved. Extremely large positive values may
  exceed BIG-IP command limits or arithmetic behavior; reject/sizing behavior
  needs an approved contract and device verification.
- Expanding `window_ms` cannot reconstruct entries that already expired.
  Settings refresh occurs on a request after the previous cached interval.
  Count-then-increment is not atomic; block expiry and actual remaining-time
  responses are not approved. Connection-local request context across
  concurrent HTTP/2 streams is unverified.
- Scoped control/reset, safe data-group operations, short-throttle behavior,
  and other acceptance criteria remain incomplete. See the
  [acceptance matrix](../../ACCEPTANCE-v0.4.x.md).

## Recommendation: implementation and test handback

1. Rerun the proxy-group regression tests, then address IPv6 identity
   equivalence and numeric limits without inventing policy. Continue remaining
   accepted slices.
2. Obtain approval before committing or publishing this local checkpoint;
   verify the precise commit and source hash before transfer.
3. Give the independent tester the [device test plan](../../../docs/testing-v04-device.md),
   exact source/commit and restricted evidence. Compilation, proxy trust,
   backend/SIEM correlation, rollback, HA and performance remain blocked
   until separately authorized. No co-attachment or production change is
   authorized by this record.

## Validation evidence

Baseline at the reviewed handback: Python 3.14.3, PyST 0.1.4, 33 discovered,
28 passed, zero failed/errors, five device tests skipped, exit 0.
Before the later proxy-group error changes, the full offline suite discovered
46 tests: 41 passed, zero failed/errors, five device tests skipped, exit 0.
Two new proxy-group tests then failed against that previous source as expected.
The subsequent fix has not been validated because the test command was
interrupted; rerun the focused and complete suites.

```sh
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE \
  PYTHONDONTWRITEBYTECODE=1 python3 /path/to/ipscan/pyst.py -v --no-spinner
```

The complete output, including discovered test IDs and skip reasons, is
retained in the restricted session workspace. Skipped device tests are not
integration evidence; local results do not establish production readiness.
The public-document redactor dry-run found no replacements in the changed
documents; this does not replace a complete privacy review.
