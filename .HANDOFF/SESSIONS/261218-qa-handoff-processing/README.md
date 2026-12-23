# SwagWAF QA handoff processing

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261218-qa-handoff-processing/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Reconcile independent QA evidence and owner decisions for delivery.
# CREATED:  261218 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Situation

The [independent QA return](../261216-acceptance-discovery-gap-analysis/README.md#delivery-handoff-261218) tested iRule source commit `85b1c35de6da2e074a5be7291435e215052292c2`. Its git-blob SHA-256 is `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`. Verify-only compilation passed with controls, but the full Windows regression failed: 65 discovered, 59 passed, one failed and five device tests skipped. This is not a code-complete candidate or release acceptance.

## Background

QA's [test record](../261216-acceptance-discovery-gap-analysis/TESTING.md) separates restricted tester evidence from reported results. The Windows failure compares snapshot POSIX mode bits; it does not establish the snapshot's effective Windows ACL. No attachment, config-sync, runtime traffic test, failover or deployment was performed in the compile preflight.

The [owner's decisions](../261216-acceptance-discovery-gap-analysis/README.md#owner-decisions-261217-for-the-delivery-agent) and [HA direction](../261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question) are reflected in the [specification](../../SPEC-v0.4.x.md), [design](../../DESIGN.md#decision-40-timers-and-reset-scope) and [acceptance matrix](../../ACCEPTANCE-v0.4.x.md). Performance budget and short throttle are deferred to v0.4.2; notifications remain in v0.4.1.

## Assessment

- The Windows snapshot access policy is unresolved: a supported Windows implementation must enforce and verify appropriate ACLs; a POSIX-only policy would need explicit design and safe enforcement. Do not mask the failed assertion or assume that mode bits secure Windows files.
- The owner directed a pre-write HA guard, replaceable state reader, and an operator sync command; SwagWAF tools must never trigger config-sync. Live response shapes, freshness, pending-state override behavior and device validation remain open. No second inventory collector.
- Fixed timer behavior, remaining retry time, and explicit unblock/reset scopes still require implementation and verification. IP-only cross-VIP semantics need a precise contract.
- Persistent source-compatibility and LF checkout gates were not added in the single-file iRule fix. A target compile establishes this blob's result, not general compatibility.
- Independent review of the final tested commit, approved visuals, a complete tester handback and the [AS-BUILT checklist](../../../docs/testing-v04-device.md#as-built-checklist) remain open.

## Recommendation and tester handback

1. Review these local documentation changes before any commit; a push requires separate approval under the [delivery protocol](../../PROTOCOL.md#delivery-workflow).
2. Agree a test plan and resolve the Windows snapshot access policy before an owner-approved blocker-fix pivot. Include regression, failure cases and platform-specific security evidence. No new fix branch or device work is authorized by this handback.
3. Implement and verify the remaining in-scope features and guard under the approved plan. Rerun affected tests and the complete suite against the exact final source; disclose all failures and skips.
4. Obtain independent review of the final tested commit and owner-approved visuals. Complete a code-complete tester handback identifying source and hashes, cases, controls, rollback and evidence destinations.
5. Separately authorize the QA target, scope, window, safeguards and rollback before any device or security tests. Record results and complete the AS-BUILT checklist; do not treat compile preflight as runtime acceptance.

## Processing validation

The [processing test record](TESTING.md) covers documentation checks only. The original delivery scope and acceptance gates are not waived.
