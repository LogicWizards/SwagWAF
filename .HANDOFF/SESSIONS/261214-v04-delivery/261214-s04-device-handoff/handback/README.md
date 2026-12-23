# SwagWAF v0.4.1: Draft Handback and Start Here

```text
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Prioritized candidate status, evidence, and next-agent handback.
# CREATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

**Draft for owner review, not a completed handback, deployment authorization,
or release.** This note was written on 261215 and includes work after the
[S04 checkpoint](../README.md); that historical record remains time-bound.
Verify all current Git and test facts again at handback.

## Start here: next agent

1. Inspect the worktree and `feature/v0.4-policy-control` branch before
   changing anything. At the S04 checkpoint, subsequent source, test, and
   documentation changes were uncommitted. Agree on the reviewed candidate
   commit or approved transfer and verify its identity before another machine
   tests it. Do not infer deployment authorization from this handback.
2. Read [PROTOCOL](../../../../PROTOCOL.md),
   [FEATURE](../../../../FEATURE.md), [STATE](../../../../STATE.md),
   the authoritative [v0.4.x spec](../../../../SPEC-v0.4.x.md),
   [DESIGN](../../../../DESIGN.md), and the
   [acceptance evidence matrix](../../../../ACCEPTANCE-v0.4.x.md).
   Historical session findings describe their respective checkpoints, not
   necessarily the current implementation.
3. Review the current diff and the
   [device-test criteria](../../../../../docs/testing-v04-device.md).
   The code is a **partial candidate**, not production-ready or proven to
   compile on BIG-IP. Read the spec before selecting further implementation
   or validation work; do not infer approval from this note.
4. Rerun the complete offline PyST suite for the exact candidate. Record the
   interpreter and PyST versions, command, discovered test IDs, counts,
   skips, and exit status; obtain independent review of the final tested
   commit. Do not treat skipped device tests as passing integration tests.
5. Before any device query, mutation, or security test, the separately
   authorized tester must confirm target, source, window, test method,
   approvals, SIEM markers, candidate identity, and rollback. This Mac agent
   was not authorized to execute code on F5 appliances.

## Suggested initial QA and feedback plan

This is a prioritized first round, not a production approval or a substitute
for the detailed [device-test criteria](../../../../../docs/testing-v04-device.md).
The QA/UAT agent owns test authorization, target selection, and scheduling.
Use approved synthetic inputs; keep operational details and raw evidence in
the authorized restricted location.

1. **Identify and prepare.** Obtain the reviewed candidate commit or approved
   transfer, record its source SHA-256, rerun the offline suite, and confirm
   the QA VIP, control VIP, sources, window, permissions, markers, and rollback
   owner. Record existing rule attachments and effective settings. Prepare
   rollback before mutation; never co-attach two enforcing rules.
2. **Compile and smoke test.** On the authorized device, save and compile the
   exact source as a version-named iRule, verify its readback, and attach it
   only to the approved isolated QA path. Confirm a clean request reaches the
   backend and the control VIP and legacy attachment are unchanged. Stop and
   report a compile or baseline failure.
3. **Correlate the address end to end.** With an approved unique marker,
   compare the F5 connection peer, incoming XFF and `True-Client-IP`, the
   SwagWAF event, actual backend XFF/X-Custom-XFF headers, and the app-server
   log. Confirm actual SIEM receipt separately. Test the direct and
   Cloudflare paths when available; confirm the topology and header behavior
   with the cloud SME. Verify the current XFF-or-peer behavior, not an
   assumption that a forwarded value is authenticated.
4. **Exercise implemented isolation and controls.** Where authorized and
   available, use two isolated QA VIPs and approved synthetic sources to
   check VIP-scoped rate, violation, and block state. Test designated
   rate-observe behavior and offending-request rejection alongside a
   normally enforced source. Verify an existing block remains effective.
   If a second VIP, test source, fixture, or permission is unavailable, mark
   only the dependent cases BLOCKED.
5. **Record known limitations.** `True-Client-IP` selection and per-VIP
   settings inheritance are not implemented. Mark their required behavior
   BLOCKED, including independent per-VIP settings changes; do not infer
   settings isolation from runtime-state isolation. Assess their impact on
   the proposed pilot with the owner and cloud SME.
6. **Restore and hand back.** Complete the approved rollback and verify
   attachments, policy, control VIP, and relevant HA state by readback.
   For each case record expected and observed behavior, candidate identity,
   evidence reference, and PASS, FAIL, or BLOCKED. Report defects and
   outstanding risks separately from any recommendation for further QA or
   a production canary; missing evidence is not a pass.

Payload, burst, proxy-spoofing, HA, and rollback exercises require explicit
approval for their specific methods and effects. If an exercise is not
authorized, mark it BLOCKED rather than improvising on a live path.

## Candidate and evidence

- Per-VIP runtime isolation, cold start, and same-millisecond counting have
  local Tcl-stub coverage. Legacy state is neither migrated nor deleted.
- The working tree adds partial per-VIP shared-egress rate-observe behavior,
  including payload rejection and would-block events; the implementation has
  local stub tests but no BIG-IP compile or runtime evidence.
- The candidate selects the first incoming XFF address if valid or falls back
  to the connection peer, forwards the selected address in XFF and X-Custom-XFF,
  and logs it. XFF is an **unverified claim**, not an authenticated user;
  rate enforcement remains peer-based. The observed Tomcat value and its
  source have not been independently verified.
- The latest complete offline run used Python 3.14.3 and PyST 0.1.4:
  33 discovered, 28 passed, zero failed/errors, five device tests skipped,
  exit 0. This does not establish a final tested commit. The recorded command
  is in [STATE](../../../../STATE.md);
  see [test instructions](../../../../../tests/README.md) for runner context.
- No BIG-IP compilation, backend-header capture, SIEM receipt, HA, rollback,
  concurrency, or performance evidence was obtained for this candidate.
  The rate threshold check and increment are not atomic.

## Blockers and boundaries

- **Known issue: `True-Client-IP` is ignored.** Its input and precedence
  against XFF are not implemented; the candidate selects XFF or the peer
  instead. The owner requested proceeding to initial QA/feedback with this
  issue recorded. Confirm the actual Cloudflare header and topology with the
  cloud team and assess pilot impact. Tests requiring the header are BLOCKED;
  this does not waive acceptance or authorize production. Shared Cloudflare
  source ranges alone do not authenticate a zone.
- Settings inheritance, authenticated proxy identity, safe data-group
  snapshot/copy, scoped runtime controls, short throttling, and other
  acceptance criteria remain incomplete. See the acceptance matrix rather
  than assuming the stub tests cover the feature.
- Block-expiry semantics, throttle behavior, control bridge, proxy trust, and
  other spec choices remain open. Fixed expiry and actual remaining-time
  responses are proposals, not approved decisions.
- The example data-group updater disables TLS verification and replaces
  groups without preview or backup; it is not an approved deployment path.
  Do not invent a stock REST or tmsh interface for iRule table state.
- Load and stress testing were deferred, not waived. Independent review,
  the visual, AS-BUILT, final privacy checks, and release evidence remain open.
- Keep customer data, credentials, hostnames, raw logs, and screenshots out
  of Git and chat. No live policy, device, or shared group change is implied.
