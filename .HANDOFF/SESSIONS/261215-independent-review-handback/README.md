# SwagWAF: independent review wrap and delivery handback

```text
# ABSTRACT: Portable implementation direction after independent acceptance review.
# CREATED: 261215 BY: Joe Negron - LogicWizards
# UPDATED: 261215 BY: Joe Negron - LogicWizards
# TARGET: SwagWAF v0.4.1 (draft)
# STAGE: IMPLEMENTATION-REQUIRED
```

## Situation

Return to the delivery agent for implementation. Reviewed source baseline:
`4683fb2a41859d420275e93db1c77d1e4f6837ca` on
`feature/v0.4-policy-control`. This handback changes documentation, not the
iRule. No release, tag, device mutation or production approval is included.

## Background

The candidate contains meaningful VIP-state isolation, same-millisecond
counting and partial shared-egress observe work. It is not complete except
for testing. Independent reproduction: 33 tests discovered, 28 passed and
five device tests skipped. Eight supplementary Tcl-stub probes produced six
passes and two failures: missing settings inheritance and missing the
then-presumed True-Client-IP input. The subsequently confirmed header is
`X-Client-IP`; the historical probe is not evidence that this input was
runtime-tested. No compile, backend, SIEM, HA or performance gate passed.

## Assessment

The singleton/multiple-header Tcl list branches are correct; do not reverse
them. The actual change is selection and use of client identity.

Read [spec Topic-3](../../SPEC-v0.4.x.md#topic-3-client-identity-and-backend-headers)
and [Decision-36](../../DESIGN.md#decision-36-trusted-proxy-client-resolution-supersedes-d-34-in-part).
They supersede older first-XFF and peer-only enforcement direction:

| Request path | Selected client and enforcement identity |
|---|---|
| Direct/untrusted peer | Connection peer; caller identity headers do not select identity |
| Configured trusted proxy, valid configured client input | Resolved client; Cloudflare input is X-Client-IP |
| Trusted proxy, missing/duplicate/invalid required input | Peer fallback, bounded diagnostic, normal configured rate policy |

Trusted-proxy membership authorizes the configured input, not a blanket
rate exemption. Keep the peer observable and preserve logging, payload and
other protections. Resolve once per request and reuse the result; proxy
connections may carry different clients. Account consistently for counters,
violations, blocks, source policy, payload escalation and scoped resets.

The stable 3.8.x deployed object name is intentional for in-place legacy
updates; it does not change the separately approved version-named v0.4
candidate rollout. Do not rename or repoint live objects in this work.

## Recommendation: next delivery actions

1. Verify branch, diff and source baseline; read current STATE, DESIGN, spec
   and acceptance matrix rather than treating older session notes as current.
2. Implement accepted fallback -> shared defaults -> optional sparse per-VIP
   settings. Names, five numeric keys, positive minimums and inheritance are
   already settled. Do not re-ask them. Surface any genuinely unresolved
   malformed-value, settings-freshness or state-transition behavior with a
   concrete recommendation; do not stop unrelated approved work.
3. Implement the confirmed client contract and output compatibility:
   X-Forwarded-For, legacy X-Forward-For and existing X-Custom-XFF.
   Remove inbound output copies and populate consistent selected values.
   Do not add every known header or invent a general alias UI.
4. Add focused regression cases for spoofed direct input, trusted proxy
   input/fallback, different clients sharing a connection, independent
   resolved-client counters/blocks, no proxy-wide inherited bypass, aliases,
   and VIP settings/state isolation. Run complete offline PyST and disclose
   all skips. Tests must exercise payload handling as well as request setup.
5. Return the exact source commit/hash, changed-file summary, reproducible
   test command/results, outstanding criteria and rollback/runbook updates.
   Do not describe partial implementation as a finished feature awaiting QA.
   Preserve all 21 acceptance criteria unless the owner explicitly changes scope.

The independent acceptance agent owns device compilation, correlated
BIG-IP/backend/SIEM checks, HA, rollback and performance testing when delivery
returns, subject to explicit target/method approval. Do not deploy from this
handback. AVD discovery, future admin UI and NGINX parity do not block these
approved implementation slices.

## Artifacts and validation

- [Current spec](../../SPEC-v0.4.x.md)
- [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md)
- [Current state](../../STATE.md)
- [Consumer/admin XFF guide](../../../docs/XFF-101.md)
- [Merged WAF/TCO comparison](../../../docs/CompetitiveAnalysis.md)

This wrap also moves incident-specific XFF follow-up into STATE and keeps the
consumer guide separate from delivery evidence. The comparison incorporates
SwagWAF/toolkit operational value without promising commercial WAF parity,
guaranteed savings or an already-delivered unified management plane.

Documentation validation: relative links/footnotes/fences and Git whitespace
checks; publication redactor dry-run and identifier review before commit.
No new product tests were run for these documentation-only changes.

## Lesson

Lead with unfinished coding and closed decisions. Keep public explanation,
implementation direction and incident evidence in their appropriate records;
do not make the owner reconstruct the handback from chat.
