# SwagWAF v0.4.1 acceptance discovery: gap analysis

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/SESSIONS/261216-acceptance-discovery-gap-analysis/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Independent discovery pass on delivery checkpoint 9a02e6e: test
#     harness limits, reproduced results, criterion gaps and parallel lanes.
# CREATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261217 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# STAGE:    QA HANDOFF (not an acceptance verdict)
# --------------------------------------------------------------------------
```

## Delivery handoff, 261218

The owner requested wrap and publication of this QA feedback, not release or deployment. The tested iRule is commit `85b1c35de6da2e074a5be7291435e215052292c2`, SHA-256 `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`. It passed verify-only compilation on the QA standby, with passing positive and negative controls. **The regression is not green:** 59 passed, one failed, five live-device tests skipped; exit 1. No VIP attachment, runtime test, SIEM correlation or deployment was performed.

Delivery agent next actions:
1. Address the Windows snapshot access-policy failure without hiding it: implement and test the supported Windows ACL policy, or explicitly make the updater POSIX-only with a safe enforcement and test. POSIX mode bits alone do not prove a restrictive Windows ACL.
2. Add source-level compatibility checks to catch unsupported iRule commands and the observed source-character issue; add LF checkout or document blob-based hashing. The device accepted the revised source, but stock Tcl stubs alone did not catch the earlier failures.
3. Incorporate the [owner decisions](#owner-decisions-261217-for-the-delivery-agent), especially fixed block and violation windows, actual remaining retry time, explicit reset scope, v0.4.2 deferrals and no programmatic config-sync. See the [HA assessment](HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question) for the pre-write guard and future toolkit direction.
4. Return a new commit and test evidence for independent QA. Runtime, canary, rollback and production acceptance require their own authorized plan; no acceptance is implied by this handoff.

Device identifiers, credentials, local helper scripts and raw evidence remain outside this publication. Earlier sections below record historical findings, not the current candidate status.

## Situation

Owner asked the acceptance agent for a discovery pass after the delivery agent checkpointed partial v0.4.1 work at `9a02e6e6377470dd22f7e6548cff8830d474f4a1` and estimated 150+ hours to completion. Goal: honest, fast feedback and identification of work that can run in parallel. This is not the final independent review; that gate applies to the eventual code-complete candidate commit.

## What the "BIG-IP simulator" is

There is no F5 emulator in this repository. [test_irule_vip_isolation.py](../../../tests/python/test_irule_vip_isolation.py) loads the real iRule source into stock `tclsh` and replaces F5-only commands (`when`, `virtual`, `IP::*`, `TCP::*`, `HTTP::*`, `class`, `table`, `log`, `clock`) with small Tcl stand-ins. Each test sets headers, clock or data-group contents, fires an event such as `HTTP_REQUEST`, and checks the response status, rewritten headers and log context.

**Good evidence for:** branch logic, settings inheritance, key construction, header normalization, per-VIP separation and regression of specific bugs, in milliseconds, with no device.

**Cannot prove:**
- That the iRule compiles and validates on the target TMOS release.
- Real `table` semantics: timeouts, `-notouch`, subtable limits, memory pressure, and distribution across TMM instances.
- Concurrency and atomicity: the rate check and increment are not atomic, and stubs run one request at a time.
- HTTP/2 stream isolation versus sequential requests on one connection.
- Strict address parsing and route domains (stub `IP::addr` is permissive, as the matrix notes).
- HA failover, mirroring, rollback, performance, backend receipt of aliases and SIEM parsing.

F5 provides no official offline emulator. Real behavior needs BIG-IP Virtual Edition (VE) or an authorized lab partition.

## Reproduction (Windows host, 261216)

- Runner: `python <ipscan>/pyst.py -v --no-spinner` from the repo root, bytecode disabled, `PYST_MODE` unset.
- First run: 3 passed, 44 errors, 5 skipped. Every error was `FileNotFoundError`: `tclsh` was not on PATH. Not a product defect.
- With Git for Windows' bundled Tcl 8.6.18 (`C:\Program Files\Git\ucrt64\bin`) prepended to PATH for that process only: **52 tests, 47 passed, 0 failed, 5 skipped**. The skips are the post-deploy device tests (no approved `SWAGWAF_VIP`).
- Consistent with the delivery record's 45/50 plus two later IPv6 state-key tests. Source changes are not independently reviewed here beyond spot checks.
- [tests/README.md](../../../tests/README.md) documents the `tclsh` prerequisite but not a Windows source for it.

Spot check: `test_forwarded_claim_does_not_change_rate_enforcement_peer` and `test_forwarded_xff_client_is_logged_and_sent_to_backend` use a direct, untrusted peer. Ignoring the caller's claim there matches [Decision-36](../../DESIGN.md#decision-36-trusted-proxy-client-resolution-supersedes-d-34-in-part); the names are ambiguous, not wrong.

### Rerun at `d222116` (261217, Windows host)

Same runner and Git-bundled Tcl. **65 tests: 59 passed, 1 failed, 5 skipped** (device tests). The delivery record reports 60 passed on its macOS host.

The failure is `test_update_dg.SafeApplyTests.test_apply_snapshots_then_mutates_once_then_reads_back`: it asserts the pre-apply snapshot file mode is `0o600`, but Windows returned `0o666`. POSIX mode arguments do not establish an owner-only Windows ACL; the effective ACL has not been verified. Fix options for the delivery agent: apply and verify an owner-only ACL on Windows, or explicitly enforce POSIX-only support. Do not simply skip the test without addressing the access policy.

## Assessment: criterion gaps

From the [acceptance matrix](../../ACCEPTANCE-v0.4.x.md) at `9a02e6e` (percentages are planning estimates, not measurements):

| Band | Criteria | Gap type |
|---|---|---|
| 50% (10) | AC-01 baseline, AC-02 settings, AC-03 VIP isolation, AC-04 source modes, AC-05 shared egress, AC-06 trusted identity, AC-07 backend aliases, AC-12 freshness, AC-13 event provenance, AC-16 PyST suite | Offline logic exists; device evidence and some decisions remain |
| 25% (4) | AC-11 DG operations, AC-17 visual/runbook, AC-18 timers, AC-20 dark launch | Partial design or parsing only |
| 0% (7) | AC-08 scoped unblock, AC-09 scoped reset, AC-10 control authorization, AC-14 target validation, AC-15 performance, AC-19 notifications, AC-21 short throttle | Not started, or blocked on decisions or a device |

No criterion is complete. The 0% group splits three ways:
- **Needs owner decisions first:** AC-19 (notification design) and AC-21 (throttle values and behavior). Also related: AC-18's fixed-versus-renewable block and violation windows, and numeric maxima under AC-02.
- **Separable build work:** AC-08, AC-09 and AC-10 (control bridge and authorization). These are mostly off the iRule hot path. AC-11 (safe DG preview, snapshot and apply) is at 25%, not 0%, but belongs in the same lane.
- **Needs a device:** AC-14 and AC-15. Device evidence is also the remaining half of most 50% items.

Documentation drift: [FAQ.md](../../../FAQ.md)'s v0.4.1 inventory is current, but later legacy answers still say rate enforcement keys on the L4 peer and log the left-most XFF from trusted proxies. Those describe v0.3.8.1 behavior and conflict with Decision-36 unless labeled historical.

## Recommendation: parallel lanes to cut the 150-hour path

1. **Owner decision batch (short, one sitting).** Settle all open policy choices in one form: block expiry (fixed or renewable), violation window, short-throttle threshold/duration/response/recovery, numeric maxima, unblock/reset selector semantics, and whether notifications (AC-19) and performance budget (AC-15) stay in v0.4.1 or defer to v0.4.2. Deferral is the largest single scope reduction, and the owner's call.
2. **Device lane (biggest de-risker).** An authorized BIG-IP VE lab, ideally two VEs for HA, runs the compile, `table` timing, concurrency, HTTP/2 and performance checks. It can be prepared in parallel with coding. Target and method need explicit approval.
3. **Control-plane build lane.** AC-08 to AC-11 are mainly Python/iControl tooling. A second delivery agent could take this with its own tests, without touching the iRule hot path.
4. **Core iRule lane.** The delivery agent keeps the hot path: AC-18 timers, AC-21 throttle once decided, the HTTP/2 context fix and the remaining source modes.
5. **Acceptance lane (this agent, now).** Adversarial offline tests for Decision-36 edge cases (IPv6 spellings, duplicate/invalid headers, proxy-in-trusted-subnet), Windows-portable test instructions, and reconciling the legacy FAQ. Then device acceptance when lane 2 is available.

Lanes 3 to 5 can start immediately. Lane 1 unblocks most of lane 4 and should come first.

## Owner decisions, 261217 (for the delivery agent)

Recorded by the acceptance agent from the owner's answers. Each one closes a "needs owner decision" item. None authorizes device work, push, merge or deployment.

- **Block expiry: fixed.** Blocked retries never extend the block. Keep the `table lookup -notouch` behavior proven in v0.3.8.
- **`retry_after` / `Retry-After`: actual remaining seconds.** Store the block expiry time and report what remains, not the configured `block_seconds`.
- **Violation window: fixed from the first violation.** The default is `violation_window_seconds` 30. Later violations don't extend it.
- **Unblock/reset scope (Acceptance-Criterion-08 [AC-08] scoped unblock, Acceptance-Criterion-09 [AC-09] scoped reset): an explicit scope is required.** The scope is a VIP, an IP, or VIP+IP. All-VIPs only with an explicit flag plus confirmation; no implicit global default.
- **Deferred to v0.4.2:** Acceptance-Criterion-21 [AC-21] short throttle and Acceptance-Criterion-15 [AC-15] performance budget. Still record device timings as evidence, with no pass/fail gate. **Not deferred:** Acceptance-Criterion-19 [AC-19] notifications remains in v0.4.1.
- **Data-group updater HA sync: decided by owner direction 261217 11:32.** No programmatic config-sync from SwagWAF tools; sync only through the console or our dashboards. Build a pre-write guard and print the sync command; read state through a replaceable function (live REST now, the A2M8 collector/libs API later). Details and QA caveats in [HA-SYNC-ASSESSMENT.md](HA-SYNC-ASSESSMENT.md#owner-direction-261217-1132-supersedes-the-open-abc-question).
- **Authorization to proceed: pending.** The owner and delivery agent are finalizing a test plan built on quick MVx proofs. The acceptance agent will assess that plan when it is pushed. Until then, the existing STATE gates stand.

## Review of the early QA handoff `ebbb564`, 261217

The acceptance agent reviewed the delivery agent's [early QA handoff](../261217-v041-qa-preflight/README.md). It's documentation-only: no source changes since `d222116`.

**Verdict: usable as an early-feedback handoff; not an authorization to touch a device.** The framing is sound:
- Compile-only isn't acceptance.
- Standby and partition don't isolate a change.
- No VIP attachment and no data-group changes.
- An unclear prerequisite is BLOCKED.
- The tester return template is per case.

Checked facts:

| # | Finding | Evidence | Action |
|---|---------|----------|--------|
| R-1 | **Owner decisions and the HA-sync direction never reached the delivery agent.** This folder (owner decisions 261217, HA-SYNC-ASSESSMENT) is untracked on the acceptance host. `ebbb564` doesn't reference them, and STATE still lists the items as open. | `git status` on the acceptance host; `ebbb564` diff | Owner approves committing and pushing this folder. Then the delivery agent adds it to STATE "Key links". |
| R-2 | **The iRule digest only matches the committed blob, not a Windows working copy.** `git show d222116:src/iRule-SwagWAF.tcl` hashes to `307fcfd8…`, matching the handoff. A Windows checkout with `core.autocrlf=true` gives `f40bb48e…` (629 CRs). A Windows tester would get a false digest mismatch, or upload CRLF source. | Local hash check; `git ls-files --eol` shows `i/lf w/crlf attr/` (no `.gitattributes` in the repo) | Add `*.tcl text eol=lf` to `.gitattributes`, or have the tester hash `git show <commit>:src/iRule-SwagWAF.tcl`. Add this to the template. |
| R-3 | **`dict` is a probable compile blocker, not just an editor warning.** Evidence:<br>• 8 uses, all in `when HTTP_REQUEST` (line 141). Lines 281–286 read the cache unconditionally, so **every request** on an attached VIP runs `dict`.<br>• Introduced in `9a02e6e` (261216 checkpoint). Tags `v0.3.8` and `v0.3.8.1`, the device-proven baseline, contain no `dict`, so it has never run on a BIG-IP.<br>• `dict` arrived in Tcl 8.5. F5's iRules reference points to K6091 for the base Tcl version; that article needs JavaScript and didn't render. Agent recall, not verified: iRules are based on Tcl 8.4.<br>• If unsupported, the best case is that the save fails at compile, which is safe. The worst case is a runtime error on every request, which resets connections on the canary VIP. Only a compile preflight or a VE can tell which.<br>• The stub harness can't simply disable `dict`, because its own stubs use it. | `Select-String` and event mapping on the source; `git log -S`; tag check; clouddocs [Disabled Tcl Commands](https://clouddocs.f5.com/api/irules/DisabledTclCommands.html) | **Delivery agent:** replace `dict` with discrete cached variables or a flat list (low cost). **Harness:** keep stub `dict` usage out of the rule's namespace, and add a test that fails when the rule source contains `dict` or other 8.5+ commands, so `tclsh` 8.6 stops masking it. **Compile preflight** confirms either way. |
| R-4 | Stale STATE line: "push requires separate approval" after the push happened. | `ebbb564` STATE diff | Tidy at the next STATE update. |
| R-5 | The prior test count, "60 passed" (on `9a02e6e` plus a working tree), doesn't match the acceptance rerun on Windows at `d222116`: 59 passed, 1 failed, 5 skipped. The failure is the `0o600` snapshot-mode assertion, which Windows doesn't honour. | Rerun section above | Decide whether a Windows host is a supported operator host. If yes, restrict the snapshot ACL; if not, skip the test on Windows with a stated reason. |
| R-6 | The plan doesn't yet include the pre-write guard (no programmatic sync) from the owner's HA-sync direction. | HA-SYNC-ASSESSMENT owner direction 261217 | Add it to the delivery scope once R-1 lands. |

**Not run here:** offline suite at `ebbb564` (no code change since the `d222116` rerun), device work of any kind, or the delivery agent's validators (not in this repo).

## Not done in the initial discovery pass

No source changes, commits, pushes, device queries or deployments. Acceptance-agent drafts from 261215 remain stashed (`stash@{0}`), awaiting reconciliation with the new STATE.

## Device compile check on the QA standby, 261217 17:08–17:15

Ran a local tester-only helper in verify mode on the QA standby.
- Verify mode runs `tmsh load sys config merge … verify`; the helper queried for temporary rules afterwards. In this initial run non-200 readbacks were not distinguished from 404, so absence was not conclusively verified.
- The target's failover device group reported autosync disabled.
- Sync status was "green | In Sync" before and after every run.
- The candidate is the `d222116` git blob, SHA-256 `307fcfd8…`, with LF line endings.

| Case | Result | Device message |
|---|---|---|
| Syntax-error control (must fail) | PASS (rejected) | `can't parse TCL script` |
| Positive control | PASS (compiled) | – |
| Unknown-command probe | Rejected | `undefined procedure: qa_probe_not_a_command`, so unknown commands are caught when the rule is saved |
| `dict` probe | Rejected | `undefined procedure: dict` |
| **Candidate `d222116`** | **FAIL** | `:61: braces are required around the expression` at `when RULE_INIT {` |
| `RULE_INIT` only | Rejected | same as above |
| `RULE_INIT` with ASCII `-` in place of `—` | Compiled | – |
| Whole rule, em-dashes in code lines only replaced | Rejected | same `:61` error, so em-dashes in comments inside an event also break it |
| Whole rule, all 10 em-dashes (U+2014) replaced | Rejected | `:232: undefined procedure: dict` at `dict get $swag_settings_cache settings_cache_ms` |

Conclusions:
- **R-3 (`dict`) is confirmed on the device.** It is a compile failure, not a runtime one: the rule can't be saved.
- **R-7 (new): source-character issue.** Replacing the em-dashes in the event allowed the isolated event to validate. This does not establish a general non-ASCII limitation or identify the exact transport interaction.
- **The delivery agent's smoke and sanity tests were not sufficient for the old candidate.** Local `tclsh` 8.6 accepted it; target verification exposed failures.
  - Add source compatibility checks and target compile evidence before handoff; avoid treating a proposed command blacklist as proof of full device compatibility.
- Errors were reported one at a time; the updated candidate subsequently passed the compile check below.

## Device compile recheck, 261218 00:14

- Branch: `feature/v0.4-policy-control`; source commit `85b1c35de6da2e074a5be7291435e215052292c2`.
- Git blob SHA-256: `3b222f2a41a26e443b2a91dd497a48ca438fc1a3a60bde0f8c0336ac3c108ab5`. The Windows working copy remains CRLF; the device check used the git blob.
- Authorized scope: compile verification on the QA standby, with no rule attachment or config sync. The device software version was not independently read in this run.
- **Compile: PASS.** Positive control compiled; malformed-syntax control was rejected; unknown-command and `dict` controls were rejected. The candidate compiled. Readback returned 404 for each temporary rule.
- The target reported standby, autosync disabled, and green / In Sync both before and after. Upload cleanup returned success. No runtime, traffic, backend, SIEM, failover or deployment acceptance is implied.
- Restricted device evidence: `compile-check-261218-001427.json` in the agent session's `files/compile-check` folder.
- Offline regression: Python 3.14.11, Tcl 8.6.18; `python -m unittest discover -s tests\python -p 'test_*.py' -v`. **65 run: 59 passed, one failed, five skipped; exit 1.** The existing failure is the Windows `0o600` snapshot mode assertion in `test_apply_snapshots_then_mutates_once_then_reads_back`. All 41 Tcl stub tests passed. The five post-deploy tests were deliberately not run.
- No compatibility test gates or LF checkout policy were added in `85b1c35`; that commit changed only the iRule. The previous observations establish this candidate's compile result, not a general claim that every non-ASCII character fails on BIG-IP.

## Full PyST regression, 261218 00:18

- Candidate: `85b1c35de6da2e074a5be7291435e215052292c2`; no candidate source changes since the device compile check.
- Runner: PyST v0.1.4, Python 3.14.11, Tcl 8.6.18 on Windows. Command from the SwagWAF root: `python <ipscan>/pyst.py -v --no-spinner`, with Git's Tcl on PATH and device-test switches unset.
- Result: **65 discovered, 59 passed, one failed, five skipped; exit 1.** All 41 iRule Tcl stub cases passed. The failure is `test_apply_snapshots_then_mutates_once_then_reads_back`: Windows reported mode `0o666`, not the test's required `0o600`. The snapshot implementation uses POSIX mode arguments; this run does not establish a restrictive Windows ACL. Do not mask the failure without addressing and testing the actual Windows snapshot access policy.
- All five skipped cases require a deployed candidate and an approved QA target. No post-deploy traffic, barrage, rollback or SIEM correlation was run. The previously recorded verify-only device compile is not a substitute.
- Full runner output is retained in restricted tester evidence. Regression and acceptance remain open; no deployment performed.
