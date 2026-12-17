# SwagWAF v0.4.1 delivery continuation

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/SESSIONS/261216-v041-delivery-continuation/README.md
# --------------------------------------------------------------------------
# ABSTRACT: Delivery review checkpoint, local evidence and remaining gates.
# CREATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# STAGE:    REVIEW
# --------------------------------------------------------------------------
```

**Prepared for owner review, not closed.** See the [session test record](TESTING.md) and [delivery agent toolchain](../../PROTOCOL.md#delivery-agent-toolchain). Preserve this record when the session closes.

## Situation

Delivery continues on `feature/v0.4-policy-control`. The published checkpoint is `9a02e6e`; the data-group updater, tests and documentation since then are uncommitted. The owner will review the complete working tree in GitKraken or GitLens before commit. Push remains on hold. Earlier status notes below describe their own checkpoints. The candidate is not code-complete, independently approved, compiled on BIG-IP, or authorized for deployment.

The owner needs a code-complete handback for a separate QA agent. Device, backend, SIEM, HA, rollback and performance evidence follow that handback under separate authorization. This Mac agent is not authorized to perform device work.

## Background

Recovered the original multi-day delivery request and subsequent decisions from session `944f7f47-b31e-439a-a8fa-0686cfed6f01`, then read the project handoff history. The [v0.4.x spec](../../SPEC-v0.4.x.md) is authoritative; older handbacks reflect their own checkpoints and do not supersede later decisions. The independent reviewer must review the final tested commit; the preliminary review below does not fulfill that gate.

## Assessment

- The previous proxy-group error regressions now pass locally. Settings inheritance, trusted-proxy `X-Client-IP` selection, three backend aliases, selected-client enforcement and source exceptions remain locally tested candidate behavior, not device evidence.
- A new local regression reproduced a trusted-proxy rate-bypass risk when the peer and selected IPv6 address use different textual spellings. The same-family comparison now uses `IP::addr`; the regression and a bounded comparison-error rejection test pass with Tcl stubs. BIG-IP behavior and route-domain and mapped-address cases remain unverified.
- The independent preliminary review's separate IPv6 state-key finding was reproduced and corrected locally. See the [before/after evidence](#261216-ipv6-state-identity). Target behavior and independent confirmation remain open.
- The reviewer also identified a potential HTTP/2 interleaving risk: request context used by payload inspection may be overwritten by another stream. Stream-variable semantics and an interleaved reproduction need verification.
- Synthetic settings examples were added and the trusted-proxy example's obsolete XFF-only description was corrected. No examples were deployed.
- The [data-group updater](../../../examples/data-groups/update-dg.py) has local parsing and mocked reconciliation coverage, not device acceptance.

## Validation evidence

Earlier offline PyST run before the state-key tests: Python 3.12.5, PyST 0.1.4; 50 discovered, 45 passed, zero failed/errors, five device tests skipped, exit 0. Test IDs and skip reasons are in the restricted session workspace. The runner was invoked from the repository root with `python3 /path/to/ipscan/pyst.py -v --no-spinner`, device-test environment switches and `PYST_MODE` unset, and bytecode disabled.

The tested source SHA-256, unchanged before and after the run:

```text
dc157a169dfb00f273c426488be6a2f34948323898d9831fcdad9f65864f225d
```

This identifies uncommitted source, not a compiled or deployed iRule. The test run predates subsequent documentation and example edits. A final full suite and independent review must match the eventual candidate commit.

## Recommendation and open gates

1. Verify IPv6 state-key equivalence on the target after handback. Separate the HTTP/2 stream-context question from sequential connection reuse.
2. Continue approved implementation slices. Scoped controls, safe data-group operations, short throttling and other accepted criteria remain incomplete; unresolved policy choices require owner decisions, not invented defaults.
3. Keep the [acceptance matrix](../../ACCEPTANCE-v0.4.x.md), test evidence, tester handback and AS-BUILT checklist current. Preserve the approved visual-review process and the independent final-review gate.
4. Present a coherent local checkpoint for owner approval before committing; do not push, merge, tag, query a device or deploy without specific approval.

## Process lesson

The continuation updated STATE and test evidence but did not create an active session SBAR until the owner raised the omission. Record material decisions, tests, reviews and blockers here as work proceeds rather than waiting for wrap.

## Handoff protocol re-entry, 261216

Apply the [local protocol](../../PROTOCOL.md) and its recorded v0.5 adaptation. Keep STATE current, append material evidence, preserve closed records and reconcile before handback. Resolve decisions from the specification and source evidence rather than relying on chat continuity.

## 261216: Acceptance-to-implementation readback

The implementation agent manually received and read the acceptance agent's portable startup brief via the owner. This confirms receipt here, not automatic loading, a release decision or receipt by QA. The pasted relative work-order and retrospective links lack their original parent directory. The [independent handback](../261215-independent-review-handback/README.md), recovered owner request and [current acceptance contract](../../SPEC-v0.4.x.md#topic-5-acceptance-criteria) remain the delivery basis. Local and remote feature tips matched `ebe23b22b7ac84dd7ff46aae91f63ddf914563a5`; 12 modified files and two untracked session folders were local only.

**Why this work matters:** the pilot needs operators to tune one virtual server without changing another and to reconcile the client seen by the application with the security event for that same request. Neither an HTTP status nor a successful test process proves those outcomes.

**Known tensions and next action:**

- [Decision-36 (resolved client)](../../DESIGN.md#decision-36-trusted-proxy-client-resolution-supersedes-d-34-in-part) overrides historical first-XFF, `True-Client-IP` and peer-only enforcement notes. Compare equivalent IPv6 representations using the same VIP and distinct client/VIP controls. The same client must share rate, violation and block state without changing the address supplied to logs or backend aliases.
- A single-context Tcl stub cannot settle BIG-IP HTTP/2 event isolation. Keep that separate from evidence of sequential requests on a reused connection.
- Documentation starts with the requirement and pass criteria; append actual results as work proceeds. The research drafts do not change the local protocol, authorize new policy or justify replacing the project's test runner. The supplied Markdown validator reported nine header issues on the active record before the opening fence was corrected. Closed sessions were not changed.
- This is an implementation checkpoint, not a wrap. Return the exact tested candidate, review findings, evidence references and remaining gates to the designated tester after code completion. Record the tester's readback separately; delivery to QA has not occurred.

## 261216: IPv6 state identity

**Pass condition:** equivalent IPv6 spellings on one virtual server share rate, violation and block state, including payload escalation. A different client, VIP, route domain or address family does not share that state. Backend headers and logs retain the selected address, not the internal key.

| UTC | PyST scope and evidence ID (restricted) | Discovered | Passed | Failed | Errors | Skipped | Exit |
|---|---|---:|---:|---:|---:|---:|---:|
| 09:02:16 | `irule` before fix, `swagwaf-test-JQGRFcEv` | 41 | 39 | 2 | 0 | 0 | 1 |
| 09:12:33 | Full after fix, `swagwaf-test-kTLGwCYG` | 52 | 47 | 0 | 0 | 5 | 0 |

The first run used the preceding `dc157a16` source. Both failures in the [iRule suite](../../../tests/python/test_irule_vip_isolation.py) passed in the second run:

- `test_equivalent_ipv6_clients_share_rate_violations_and_block_per_vip`: four spellings previously returned `200 200 200 200` with no repeat event. They now return `200 429 429 429` with one repeat event; another VIP and another client remain unaffected. The forwarded spelling is intact.
- `test_ipv6_payload_state_preserves_route_domain_and_address_family`: `403 200 200 200` became `403 429 200 200`. The mapped IPv6 equivalent sees the block; a different route domain and native IPv4 do not.

The [iRule](../../../src/iRule-SwagWAF.tcl) now normalizes only the state identity to fixed-width lowercase IPv6 words plus the original route-domain suffix. It retains the original selected address for policy lookup, logging and forwarding. Python 3.12.5 / PyST 0.1.4 ran all 41 iRule and six parser tests successfully; only the five post-deploy tests skipped. The before and after hashes matched within each run. After-fix source SHA-256:

```text
307fcfd837819534a92a0cb2cf38c21b3675ecf0f55fd58cf8b82df03a5282e5
```

The local source matched that digest on readback. The saved result includes test IDs, skips and exit status. The nine SwagWAF files modified at that checkpoint share version `0.4.0.2`; the six Markdown headers passed the owner-supplied validator and a separate repository-relative `NOTES:` path check. The release target remains v0.4.1.

## 261216: Evidence and tester preparation

The [acceptance matrix](../../ACCEPTANCE-v0.4.x.md#acceptance-matrix) now separates observed results from planned verification. Comparing both directions first exposed six mismatched case references. After correction the 21 spec criteria and 22 [tester cases](../../../docs/testing-v04-device.md#test-evidence-and-verdicts) agree on all 38 relationships. All 29 named local tests in the matrix were present as passes in the full log. The [nine-step AS-BUILT checklist](../../../docs/testing-v04-device.md#as-built-checklist) includes rollback, access removal and evidence return. It is not an execution record or a QA receipt.

**HTTP/2 remains a target question.** `HTTP_REQUEST` sets the selected scope, event context, observe mode and settings later used by `HTTP_REQUEST_DATA`. The local fixture runs those bodies in a single Tcl scope and stops the request body before collection. It can verify sequential reuse, not stream scheduling or variable lifetime. The [F5 HTTP/2 reference](https://clouddocs.f5.com/api/irules/HTTP2.html) describes a pre-14.1 variable issue, not the selected v17.x profile. [Stream ID](https://clouddocs.f5.com/api/irules/HTTP2__stream.html) is documented but its use across both events is not established by that example. Do not infer per-stream safety or a device defect. Test-07a (stream isolation) requires actual overlap, both completion orders and independent correlation.

## 261216: Configuration inventory and timer explanation

The owner requested a configuration table with implementation status, versions and competitive comparisons, and a growing distributable FAQ. The [FAQ inventory](../../../FAQ.md#what-can-i-configure-in-the-v041-candidate) distinguishes DG settings, source-edited controls and incomplete proposals. Status percentages use a coarse stated rubric, not measured completion; unknown vendor equivalence is not labeled absent. Tagged v0.3.8 confirms an upper-bound version for the legacy controls; earlier exact introductions were not established.

The [block-timer explanation](../../../FAQ.md#why-can-a-blocked-client-receive-an-inaccurate-retry-time) separates current `-notouch` lookup behavior from potential replacement by block creation, and configured `retry_after` from actual remaining time. The owner has **not** chosen fixed versus renewable expiry, actual remaining time reporting, or a violation-window policy. No runtime code changed in this documentation checkpoint and no target behavior was verified.

The owner wants to see the inventory before wrapping and explicitly placed the **remote push on hold**. This remains an active checkpoint: no QA handback, commit, independent final review or release is implied. Other acceptance, visual-approval and later device-evidence gates remain unchanged.

The initial header and reference checks did not return results and were not counted as passes.

## 261216: Competitive inventory refinement

The owner requested separate vendor columns, including distinct F5 BIG-IP ASM/Advanced WAF and Distributed Cloud, for an at-a-glance roadmap comparison. The [FAQ inventory](../../../FAQ.md#what-can-i-configure-in-the-v041-candidate) now keeps `?` for unverified equivalents and uses ❌ only for a specifically documented unsupported capability. For example, Cloudflare and AWS both have rate windows but their documented supported windows do not include the candidate's two-second default. The table cites official documentation and labels related controls that are not equivalent. Azure's primary comparison is Application Gateway, not Front Door.

This is documentation and research, not a feature decision or acceptance. The remote push remains on hold; the delivery and QA gates above are unchanged. The supplied Markdown header validator subsequently reported `OK` for FAQ, STATE and this record, exit 0.

## 261216: Comparison preview styling

The owner approved CSS for the FAQ comparison. The portable [stylesheet](../../../docs/swagwaf-preview.css) targets the nine-column inventory in VS Code Markdown preview, with explicit widths, alignment, header color and banding. The current Projects workspace registers it in its existing local settings; the FAQ explains how to opt in when SwagWAF is the workspace root. GitHub continues to render the Markdown without the workspace stylesheet. Styling is not visual approval or release acceptance.

A synthetic browser check confirmed the nine widths, header and alternate-row colors, centered status/version, and no effect on a separate smaller table. The Markdown header validator and workspace JSON parser both exited 0. The actual VS Code preview has not been visually confirmed.

The owner requested 🤔 for unverified competitor comparisons and ❌ for documented absence or non-applicability. The FAQ uses those symbols without reclassifying unknowns as absent; the existing ❌ entries apply specifically to the two-second window, not to rate limiting generally.

## 261216: Documentation TODOs and responsive preview

The owner requested the inline documentation TODOs first, single-line Markdown prose outside fenced blocks, and a tighter FAQ table for both previewers and PDF. STATE now has a relations table; the acceptance matrix has dated evidence and an explicitly coarse status rubric. Its 21 criteria remain unaccepted; percentages are planning markers, not measured completion. The three identified TODO comments were removed. Nine active delivery documents were reflowed using Markdown parse-tree comparisons; code-block content and explicit breaks were preserved. The append-only design and lightbulb history and closed session records were not reflowed. Updated document headers use repository-relative `NOTES:` values and checkpoint `0.4.0.2`. The comparison document's header fence was changed from `text` to a bare fence to satisfy the existing header validator.

The FAQ imports the [responsive stylesheet](../../../docs/swagwaf-preview.css) for Markdown Preview Enhanced; the current Projects workspace already registers it for the built-in preview. The table no longer has the previous 1,500-pixel minimum, and long inline code can wrap. A reconstructed browser fixture using all 25 FAQ inventory rows, the installed Enhanced GitHub-light theme and the actual stylesheet had no measured cell or code overflow at 480 and 620 pixels under screen and print media. Header color, alternate-row color and isolation from a smaller table were also checked. This fixture is not the actual VS Code preview, Enhanced import pipeline, exported PDF or owner visual approval; font readability and the table-of-contents overlap still need confirmation in those actual views.

The owner's Markdown header validator passed all nine touched delivery Markdown files. A separate local check found 21 ordered and dated acceptance rows, 25 nine-column FAQ rows, resolved checked local links and vendor reference definitions, no remaining owner TODO comments in those documents, and matching `NOTES:`/version fields. Reflow was idempotent and `git diff --check` passed. No source or runtime tests were rerun for this documentation-only checkpoint. The pre-existing untracked FAQ PDF was left untouched.

This checkpoint does not change the remaining implementation, exact-candidate test, independent review, QA handback, AS-BUILT execution, visual approval or device-evidence gates. Remote push remains on hold.

## 261216: Estimate and parallel continuation

The owner asked to wrap and push the staged checkpoint, then continue by breaking work into independent slices with coordinated agents. This lifts the earlier push hold for this checkpoint; it does not authorize release, device activity, deployment or any change to the acceptance criteria. The current source and tests provide local evidence for settings inheritance, proxy identification and per-VIP rate isolation, not target acceptance.

| Remaining slice | Estimated active bot-hours |
|---|---:|
| Competitor research and decision material | 4–8 |
| Identity, aliases and isolation | 6–14 |
| Timers and short throttling | 8–16 |
| Secure scoped controls and authorization | 16–32 |
| Safe data-group operations | 8–16 |
| Notifications | 8–20 |
| Final offline testing, independent review, documentation, visuals and handback | 12–24 |
| Allowance for modest competitor-informed additions | 8–24 |
| **Total** | **70–154** |

This is a low-confidence rough-order estimate of aggregate active bot effort, not measured velocity, elapsed time or a commitment. It assumes prompt owner decisions and reusable infrastructure, excludes waiting and authorized device testing and any fixes they uncover, and does not include major new feature-parity scope. The FAQ and matrix percentages are evidence-stage markers, not completion percentages to average. An unsupported runtime bridge, HTTP/2 semantics or other unapproved architecture may block or change estimates.

Two independent read-only investigations began in parallel: reusable safe data-group operations and a bounded HTTP/2 stream-isolation test. Neither is authorized to change the shared tree or query a device. Subsequent implementation slices must have disjoint file ownership or isolated worktrees, explicit integration and tests; share source or test files only sequentially. Owner decisions, final exact-candidate testing and independent review, tester receipt, AS-BUILT execution, approved visuals, and later device, backend, SIEM, HA, rollback and performance evidence remain open.

At the owner's request the staged generated FAQ PDF was removed rather than published.

The local source digest still matches the recorded offline test. Before this checkpoint, the project redactor's public-document rules reported zero replacements in all seven changed handoff documents; the nine delivery Markdown headers and staged whitespace check passed. A separate staged-file check found no private-key or common credential patterns; these checks are not a complete privacy audit. The checkpoint remains a development snapshot, not the independently reviewed final candidate.

Both read-only investigations were cancelled without findings. The data-group work continued directly; HTTP/2 stream isolation remains device Test-07a. Neither investigation counts as independent review.

## 261216: Safe data-group operations (AC-11)

[`update-dg.py`](../../../examples/data-groups/update-dg.py) implements part of the Topic-4 data-group change contract in the [specification](../../SPEC-v0.4.x.md). See [TESTING.md](TESTING.md) for the mock boundary, test results and remaining verification.

**Flow (`--apply`):** validate the input before prompting, read the live group, diff and stop if equal. Snapshot an existing group before one PUT; if the initial read returned 404, issue one POST without a snapshot. Read back, compare and check HA sync status. The default run is preview only. See the [operator guide](../../../examples/data-groups/README.md#automation--update-dgpy) for outcomes.

**Safety rules:** TLS verification defaults on. The updater requests 0700 for a new snapshot directory and creates files exclusively with mode 0600. Verify existing directory permissions separately. A transport failure or HTTP 5xx on a mutation is ambiguous: no retry and no PUT-to-POST fallback. IP records are canonicalized before comparison; route-domain suffixes, control characters, duplicates after normalization, unsafe partition or group names and a live group of a different type are refused.

**Evidence:** the offline suite rose from 47 to 60 passes, with the same five device skips. Acceptance-Criterion-11 [AC-11] moved from 25% to 50% in the [matrix](../../ACCEPTANCE-v0.4.x.md); this is local implementation and mock evidence only. Live transport, sync-status shape, device repeatability and `copy-dg` remain open. See the [FAQ](../../../FAQ.md#how-is-a-data-group-deployed) and [tester handoff](../../../docs/testing-v04-device.md#status-and-authorization). No device work is authorized here.
