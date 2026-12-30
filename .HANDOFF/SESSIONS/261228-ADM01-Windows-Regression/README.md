# ADM01 Windows regression return

```
# --------------------------------------------------------------------------
# NOTES:    README.md
# --------------------------------------------------------------------------
# ABSTRACT: Independent offline receipt of the reconciled v0.4.1 candidate.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# STATUS:   97 PASS; 1 FAIL; 5 SKIPPED; NOT ACCEPTED
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Current bootstrap | [MAC09 instructions](../261227-MAC09-ADM01-Handoff/AutoExec.Bot.md) |
| Command, identities and ACL limits | [TESTING.md](TESTING.md) |
| All discovered IDs and outcomes | [offline-results.json](offline-results.json) |
| Current acceptance evidence | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |
| Approved design | [DESIGN.md](../../DESIGN.md) |
| Prospective device workflow | [Device cases and AS-BUILT](../../../docs/testing-v04-device.md) |

## Situation and background

The owner directed ADM01 to follow the current MAC09 bootstrap using the exclusive `ADM01.QA` terminal. Initialization and a successful `date` round-trip confirmed that terminal. Fetched `dev` is `a57b50b61f6688ea22a5c69f296c641a0f3b7228`. Only the five reviewed handoff documents differ from MAC09's tested `486d1840a05b8181dfcf0731081c177bc23be937`; source, tests and configuration are unchanged.

A separate clean worktree was used for the current `dev` candidate, not the PR head. The existing checkout and its unrelated README/QA artifacts were preserved. The PR-session tool could not move this chat's workspace. The handoff's explicit current-`dev` isolation procedure was followed instead; no existing checkout was switched or pulled.

## Assessment

- **Identity PASS:** committed iRule SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`; revision `0.4.1-rc.261224.1`; opt-in header `X-SwagWAF-Build: v0.4.1-rc.261224.1`. The checkout differs from committed bytes only by CRLF line endings.
- **Windows regression FAIL:** 103 discovered, 97 passed, one failed, five skipped; exit 1. All 79 iRule Tcl-stub tests passed. MAC09's 98-pass macOS result is not reproduced on Windows.
- **Snapshot failure:** `test_apply_snapshots_then_mutates_once_then_reads_back` still expects `0o600` and observes `0o666`. The assertion and candidate were not changed. The actual snapshot function uses numeric creation modes and does not explicitly set a Windows file DACL. This alone neither proves disclosure nor verifies private access on arbitrary destinations.
- **ACL validation BLOCKED:** a synthetic temporary-directory probe inspected the actual snapshot function's output: protected parent/directory DACLs, inherited file DACL, and no rules for Everyone, Authenticated Users or Builtin Users on the inspected objects. These descriptor observations are not a complete effective-access evaluation. No real records, credentials, AD/LDAP, alternate accounts, or privilege changes were used; temporary fixtures were removed.
- **Release not accepted:** device compile/runtime, live timing/concurrency, backend/SIEM, HA, rollback, scoped control/reset, notifications, independent candidate review and owner visual approval remain open.

## Criterion return

All rows concern candidate `a57b50b61f6688ea22a5c69f296c641a0f3b7228` and the committed source hash above. The procedure is the full offline PyST run in [TESTING.md](TESTING.md), plus the cited source/design inspection; no row has a live-device approver or live scope. PASS refers only to the explicitly bounded identity or offline observation, not acceptance. Deferred requirements remain BLOCKED for this return, not failed implementation promises.

| Criterion | Verdict | Expected versus observed; disposition |
|---|---|---|
| Acceptance-Criterion-01 [AC-01] Baseline and migration | BLOCKED | Legacy-state stub passes; actual baseline/cold-start and unchanged controls need device evidence. |
| Acceptance-Criterion-02 [AC-02] Settings inheritance | BLOCKED | Inheritance, invalid values and refresh stubs pass; actual effective settings/propagation unverified. |
| Acceptance-Criterion-03 [AC-03] VIP isolation | BLOCKED | Per-VIP, same-millisecond and preference stubs pass; concurrent target counters and HA remain unverified. |
| Acceptance-Criterion-04 [AC-04] Source modes | BLOCKED | Existing exception/precedence stubs pass; broader mode contracts and complete target behavior remain open. |
| Acceptance-Criterion-05 [AC-05] Shared egress | BLOCKED | Observe, rejection and existing-block stubs pass; real aggregate traffic, expiry and controls untested. |
| Acceptance-Criterion-06 [AC-06] Trusted identity | BLOCKED | Proxy/client and IPv6 stubs pass; authenticated topology, real address semantics and HTTP/2 overlap unverified. |
| Acceptance-Criterion-07 [AC-07] Backend aliases | BLOCKED | Alias-normalization stubs pass; independent backend captures and additional format contracts absent. |
| Acceptance-Criterion-08 [AC-08] Scoped unblock | BLOCKED | No implemented/approved control bridge or precise complete selector contract. |
| Acceptance-Criterion-09 [AC-09] Scoped reset | BLOCKED | No implemented/approved reset bridge; IP-only cross-VIP semantics remain open. |
| Acceptance-Criterion-10 [AC-10] Control authorization | BLOCKED | Control authorization, denial/replay behavior and audit implementation remain open. |
| Acceptance-Criterion-11 [AC-11] Data-group operations | FAIL | Snapshot privacy assertion fails on Windows; effective arbitrary-path ACL unresolved. Other mocked checks do not prove live adapter, copy or HA behavior. |
| Acceptance-Criterion-12 [AC-12] Policy freshness | BLOCKED | Cache/expiry stubs pass; measured target propagation, stream overlap and reset freshness absent. |
| Acceptance-Criterion-13 [AC-13] Event provenance | BLOCKED | Discovery cap, invalid inventory, throttling and cleanup stubs pass; actual inventory completeness, SIEM/backend correlation and log volume unverified. |
| Acceptance-Criterion-14 [AC-14] Target validation | BLOCKED | Local source identity passes; no compile/readback or runtime evidence for this exact source. Older compile evidence is not substituted. |
| Acceptance-Criterion-15 [AC-15] Performance budget | BLOCKED | Numerical budget deferred to v0.4.2; no device timing measurements in this offline run. |
| Acceptance-Criterion-16 [AC-16] Complete PyST suite | FAIL | Expected green regression; observed 97 pass, one fail, five skipped, exit 1. Integration cases remain blocked. |
| Acceptance-Criterion-17 [AC-17] Visual and runbook | BLOCKED | No owner-approved final visual or completed operator walkthrough/AS-BUILT. |
| Acceptance-Criterion-18 [AC-18] Timers | BLOCKED | Fixed-window, retry, indefinite-timer and expiry-update stubs pass; real timing, concurrency and mirroring unverified. |
| Acceptance-Criterion-19 [AC-19] Notifications | BLOCKED | Notification implementation, approved transport and delivery/failure evidence absent. |
| Acceptance-Criterion-20 [AC-20] Production canary | BLOCKED | Production canary is the selected path; no approved operational checklist or live action in this scope. No extra dark-launch gate imposed. |
| Acceptance-Criterion-21 [AC-21] Short throttle | BLOCKED | Owner deferred to v0.4.2; not implemented or tested here. |

## Five skipped legacy cases

Each case currently has verdict **BLOCKED**, not PASS or an agreed non-applicable waiver. All five send POST requests to `/v1/chat/completions`; no request was sent. The owner must confirm that route, its backend behavior and equivalent evidence if unsuitable.

| Case | Expected by legacy assertion | Applicability still to agree |
|---|---|---|
| Clean request | Status not 400/403/429 | Approved route and synthetic source; status alone does not prove forwarding. |
| Client-XFF request | Status not 400/403/429 | Same route; needs backend capture to establish identity/alias behavior. |
| LOW payload | Status not 400/403/429 | Actual pattern policy and SIEM evidence; the test does not assert delivery of a log. |
| MEDIUM payload | Status 400 | Optional tiered pattern DG and expected record must exist; otherwise agree a scoped equivalent or document the unsupported case. |
| HIGH payload | Status 400 or 403 | Approved payload/limits and trust preconditions; may create violation/block state. |

## Review observations and next actions

1. Keep the Windows snapshot failure open. Agree the supported Windows snapshot access policy and demonstrate effective access on the actual destination class before changing implementation or replacing the POSIX assertion; do not simply skip it or accept `0o666`.
2. The bounded source review found fixed-lifetime `table add -notouch`, `incr -mustexist`, remaining-time responses, complete-list discovery validation and attempted search cleanup in the expected paths. The Tcl harness is sequential and synthetic; it does not establish F5 command compatibility, atomic count/check, same-size inventory mutation behavior, expiry races or HTTP/2 safety. No additional candidate-fix request is made from these source observations.
3. Updated the current acceptance evidence to use the 261227 bootstrap and this identity. Historical device-plan links still point to the earlier working-candidate packet; use the current bootstrap's explicit identity and complete checklist, not stale unpublished-candidate descriptions. Closed session evidence is unchanged.
4. Arrange the separately assigned independent candidate review and owner visual review. No subagent, external reviewer or publication was initiated by this offline run.
5. Before any live action, obtain one complete approved checklist: change reference and approver; exact source/candidate; HA members and software; canary/control VIPs; synthetic source/request limits; participant inventory and settings; observers and monitoring; stop conditions; rollback owner; original source/attachments; DG snapshots or confirmed absence; restore/readback verification; temporary access/fixture cleanup. No secrets belong in chat.

This return is local on `review/261228-adm01-regression`, prepared for owner review. No commit, push, merge, PR, live query, deployment, traffic or config-sync was performed.
