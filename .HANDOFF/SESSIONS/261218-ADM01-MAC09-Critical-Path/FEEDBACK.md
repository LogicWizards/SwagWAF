# MAC-09 Critical-Path Feedback

```
# --------------------------------------------------------------------------
# NOTES:    FEEDBACK.md
# ABSTRACT: Ranked, evidence-based marching orders for finishing SwagWAF v0.4.1.
# CREATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards
# STATUS:   HANDOFF - OWNER/TESTER GATES PRESERVED
# --------------------------------------------------------------------------
```

## Immediate stakeholder status

Do not report QA as complete yet. The evidence currently available is: verify-only compilation passed on candidate `85b1c35de6da2e074a5be7291435e215052292c2`; offline regression had 59 passes, one Windows snapshot-permission failure, and five post-deploy skips. The owner separately reports the public-facing applications are operating behind the new iRule. First reconcile that live report with the actual deployed source hash and environment; the compile record does not establish that the tested candidate is deployed.

## Ranked marching orders

### P0 — Establish candidate and live-state identity

Record the exact commit/blob hash MAC-09 intends to deliver and reconcile it with the rule currently serving the reported applications. Distinguish production observations from QA-standby compile evidence. Preserve the currently healthy service state; do not make a production change or trigger config sync under this handoff.

### P1 — Resolve the Windows snapshot access failure

The failing assertion expected POSIX mode `0o600` and observed `0o666` on Windows. Determine and implement the approved Windows ACL policy, then test the effective access control on Windows. Do not change the test to accept a weaker mode or call this a permissions pass without evidence.

### P2 — Complete the accepted timer and reset behavior

Implement and test the owner-approved fixed block expiry, actual remaining `retry_after`/`Retry-After`, and violation window fixed from its first violation. Implement the approved explicit VIP/IP/VIP+IP unblock/reset scopes. The documented IP-only cross-VIP semantics remain unresolved; surface that for an owner decision rather than guessing. Follow the [timer decision](../../DESIGN.md#decision-40-timers-and-reset-scope) and current acceptance matrix; do not treat the assistant's uncommitted local timer experiment as an accepted candidate.

### P3 — Run compatibility and full regression on one exact candidate

Retain source-compatibility gates for the target BIG-IP Tcl environment and the observed source-character issue; make checkout/newline and hash identity explicit. Run the complete offline suite on the exact candidate and report all passes, failures, and skips. The known Windows failure must be resolved, not hidden. Post-deploy tests remain skipped until separately authorized.

### P4 — Close acceptance gates, then request the next authorization

Obtain independent review of the final tested commit, approved visuals, a code-complete tester handback, and documented rollback. Only then request separate authorization for the QA target, scope, window, safeguards, and any device/runtime checks. Deployment and production promotion remain separate owner decisions.

## Stop lines

- No configuration sync from SwagWAF tooling.
- No production rule change under this handoff.
- No device or security tests without separate authorization.
- No release/completion thumbs-up based solely on a successful compile or the owner-reported healthy-app observation.
- Keep the Gist message bridge and AutoExec.BOT integration out of the v0.4.1 critical path.
