# MAC09: parallel SwagWAF delivery while ADM01 builds the deployment helper

```text
# --------------------------------------------------------------------------
# NOTES:    261222-ADM01-Parallel-Delivery/README.md
# ABSTRACT: Self-contained offline continuation; no implicit deployment authority.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# ARCHITECT: Joe Negron
# TECHLEAD:  Joe Negron
# VERSION:  0.1.0
# STAGE:    HANDOFF CONTENT; POLICY AND DEVICE ACCEPTANCE GATES OPEN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current independent receipt | [ADM01 findings](../261221-ADM01-Canary-Receive/README.md) |
| Frozen delivery instructions | [MAC09 canary package](../261222-MAC09-Canary/README.md) |
| Release requirements | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| Approved policy decisions | [DESIGN](../../DESIGN.md) |
| State | [STATE](../../STATE.md) |
| Packet checks | [TESTING](TESTING.md) |
| Separate deployment initiative | [Toolkit planning session](https://github.com/LogicWizards/a2m8-f5/blob/main/.HANDOFF/SESSIONS/261222-swagwaf-deployment-mvp.md) (to-be; local draft, not published) |

## Receive: exact checkpoint and observed results

Continue SwagWAF delivery on `feature/v0.4-policy-control`, preserving other work. Last received documentation tip: `00ddf0c`; tested source checkpoint: `d47507b5ebfa13063d3b6b356f731560a2c8d762`. If the branch has advanced, report the intervening source/test changes before applying this packet; do not reset or overwrite them.

The source is `src/iRule-SwagWAF.tcl`; LF-normalized SHA-256 is `fdcc3d92db4c7f575c58e2d5176be13d0bb5187a43953b4108074933ecc2589b`. Its build response is `X-SwagWAF-Build: v0.4.1-qa-261221-01`, enabled only through the dedicated VIP's internal String group record `canary_build_header=1`. The frozen source still says `VERSION: 0.4.0.2`. Do not edit that frozen checkpoint or reuse its hash/marker mapping after changing bytes.

ADM01 independently reproduced 84 discovered: **78 passed, one failed, five skipped** on Windows. All 60 Tcl-stub tests pass. The sole failure is the snapshot POSIX-mode assertion (`0o666` versus `0o600`); a synthetic Windows DACL probe is limited evidence, not a pass for arbitrary snapshot paths. MAC09 previously reported 79 passed, five skipped on macOS. Final delivery-document redaction reran successfully with zero replacements under the available rules.

The dedicated canary is on a production cluster. Its anonymous IIS root responds, so protected-application login is not a SwagWAF prerequisite. Exact current deployed source and marker are still unverified. No timer/warning/HA/SIEM/rollback device acceptance is established. Do not spend this lane diagnosing login, recreating the VIP or asking the owner to copy source/data-group records again.

## Lane ownership

**ADM01 owns:** the isolated direct-iControl deployment helper, Windows snapshot investigation, exact live source/group/ordered-attachment readback, and coordination of separately approved device tests. Do not duplicate its F5 transport, vault store, snapshot engine or toolkit library in SwagWAF.

**MAC09 owns:** SwagWAF source/schema/marker identity, policy regressions, remaining release-gap proposals and implementation under already approved contracts. Work offline now; do not wait for helper completion to prepare these deliverables.

## Deliver now, in this order

1. **Artifact identity:** prepare a new, independently identifiable candidate checkpoint. Correct the source metaheader revision/update entry to describe that checkpoint; assign a fresh marker if source bytes change, recompute the LF SHA-256 and explicitly link old and new identity. Keep source revision, target release, marker and Git commit as distinct fields. Rerun the complete PyST suite for the committed source; never copy previous totals as a new run. A documentation-only follow-up may record the final commit without another source edit.
2. **Pre-existing-block discovery:** reproduce the untouched-old-block gap with a focused offline regression. Deliver one smallest supported fix if the existing approved policy contract is sufficient. Otherwise return one recommended bounded approach, its required target capability/evidence, cost/limits and the exact unresolved approval; do not implement an unbounded table scan, change runtime key/schema/lifetime semantics or claim absence of warnings proves absence of blocks. Preserve per-VIP enforcement and selected `WARN_ONLY`; do not reopen that default decision.
3. **Reset/control and notifications:** provide one concise recommended contract for each unresolved gate, with concrete request/event fields, authorization/freshness/audit expectations, clearing or deduplication semantics, disabled/failure paths and focused test expectations. Distinguish approved facts from proposals. VIP, IP or VIP+IP selectors and explicit all-VIPs confirmation are selected; exact IP-only clearing semantics and the authenticated runtime bridge remain unresolved. Notifications remain required for v0.4.1, but relay/channel and failure policy are not yet approved. Do not choose an external service, add message-triggered execution, contact endpoints or implement an unapproved bridge. Name only the decisions actually preventing code delivery.
4. **Acceptance reconciliation:** update the matrix and device checklist against the new exact source, preserving unfinished requirements. Correct stale Windows evidence using ADM01's receipt, with attribution; do not weaken the POSIX assertion or label arbitrary Windows destinations private. Keep new/reused-connection, retry-header/body, fixed-expiry and two-isolated-VIP warning cases executable and bounded. Tcl stubs do not establish device semantics.

The pre-write HA guard/device adapter belongs to the deployment lane for this slice. SwagWAF's example updater must not be presented as production-safe before its own guard/snapshot requirements are met. Explicitly identify remaining dependency gaps rather than building a second deployment system.

## Return one bounded package

Return branch and local commit, source path/LF hash/revision/marker mapping, change summary, complete runner command/versions/counts/exit status, per-gap **DELIVERED / PROPOSED / BLOCKED**, precise decision requests, readiness blockers and the smallest next ADM01 action. Separate offline PASS/FAIL from device BLOCKED. Include the redactor/check scope and any denied or unexecuted checks. No new time estimate without evidence.

Wrap the local handoff session, related 5-star records, acceptance matrix and applicable trestleboard. The owner has authorized publishing this packet on `review/261221-adm01-canary`; publication makes the instructions available to fetch, but MAC09 receipt/execution must still be confirmed. Device deployment, active traffic/log tests, config save and HA sync each retain their separate scopes; this packet and Git publication authorize none of them.

## Parked, not prerequisites

DNS deletion is historically manual through the host's MMC DNS snap-in; DNS-Libs v0.4 has no working delete mechanism. ADM01's existing-VIP source/group/attachment slice must neither create DNS records nor promise automated DNS cleanup.

The owner uses ipScan manually for VIP and backend checks. Its hardcoded ports are a known limitation; arbitrary ports and JSON/YAML configuration, shared Python helpers, batching/logging/visualization, JOEML and fsDB/fsQL socialization need later roadmapping, not implementation here. No ipScan pass is evidence for an untested application port.

AAP/AS3, generic clone, repository extraction, dashboard/VSIX/MCP, federation and new research experiments remain outside this delivery lane. Preserve extension seams without adding their frameworks or dependencies today.
