# Session: v0.4.x discovery and local design checkpoint

```text
# ABSTRACT: Public-safe SBAR, Mac handoff, TDD/review loop and visual brief.
# CREATED: 261213 BY: Joe Negron - LogicWizards
# UPDATED: 261214 BY: Joe Negron - LogicWizards
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# VERSION: v0.4.x
# STAGE: DESIGN-REVIEW
```

## Situation

Owner requested a reviewable local design commit before any public push.
Implementation belongs on the owner's Mac. This session defines scope and
acceptance; it does not implement or validate v0.4.x.

## Background

Source checkpoint 961442e contains v0.3.8.1 and development handoffs following
PR #2. Earlier STATE branch claims predate that merge. Historical release
and closed-session evidence remain intact.

The prior snapshot-based v0.3.9 patch is not the source baseline and is not
included. Customer policy records, collector exports and environment details
were deliberately excluded from this public-safe packet.

## Assessment

[Feature spec](../../SPEC-v0.4.x.md) records accepted decisions for shared
defaults, per-VIP state, temporary shared-egress rate-observe, version-named
canaries and short-throttle bot deterrence. It separates proposed block expiry,
SMTP architecture and other open choices from accepted behavior.

Current code already uses block lookup -notouch, but violation windows renew
and later block-creation paths may replace state. These are distinct timers.
Per-VIP isolation does not recover individual identity behind shared NAT.

## Recommendation: implementation handoff

1. Read [PROTOCOL](../../PROTOCOL.md), [FEATURE](../../FEATURE.md),
   [STATE](../../STATE.md), [spec](../../SPEC-v0.4.x.md),
   [DESIGN](../../DESIGN.md) and [LIGHTBULB-LOG](../../LIGHTBULB-LOG.md).
   Inspect the actual Mac branch/HEAD and preserve owner work.
2. Resolve open spec choices one at a time. Do not invent approvals.
3. Continue the feature branch after an approved push makes it available.
   Do not create duplicate branches, merge, tag or publish automatically.
4. Verify current PyST CLI/interpreter and baseline discovery on that host.
5. Write reproducing behavior tests, implement the smallest slice, run PyST,
   refactor, and checkpoint the validated coherent work.
6. Coordinate authorized QA source, target, window and SIEM markers before
   device/network tests; environment switches are not permission.
7. Prove selected-source compile, backend header values, SIEM events, expiry,
   HA, rollback and measured overhead. Do not substitute stub/HTTP-only evidence.
8. Complete the review loop, visual/runbook changes and final full PyST run.
9. Deliver results for owner release/deployment approval.

### PyST contract

Current runner is [ipscan/pyst.py](https://github.com/wwwizards/ipscan/blob/main/pyst.py).
The planned standalone version is not assumed recovered. PSST parity and
autodoc experiments are future work, not a dependency for this feature.

tests/README.md documents a historical fuzzy subset command:

```text
python /path/to/ipscan/pyst.py post deploy
```

That is not the final complete-suite command. Verify runner help/docs and
record exact command, interpreter/version, discovered test IDs, counts,
exit status and skipped/not-collected required tests. No invented flags.
Keep host-specific paths out of product code.

Use existing test helpers; add only feature-relevant cases and synthetic
IPv4/IPv6 fixtures. Required integration tests must execute before DONE.
Unavailable test access is BLOCKED, not a successful skipped run.

### Copilot/fusion and GPT-6 review rounds

Owner selects available tools/models. One implementation writer and one
read-only independent reviewer; no simultaneous edits to the same branch.
Each round passes the tested commit/diff, accepted scope, test-to-criterion
map, PyST results, device evidence, findings and next bounded objective.

Reviewer prioritizes behavioral defects and missing tests over style.
Implementer reproduces accepted bugs, fixes roots and reruns evidence.
Escalate contradictory findings or missing policy/access to the owner;
do not loop endlessly or manufacture a green result by dropping criteria.
Final review must match the final tested commit.

### Infographic brief

Select existing process-flow, inspection-engine and keyfeatures images with
the owner; preserve historical award artwork/claims. Start with a reviewable
Mermaid/SVG draft before final image rendering.

Depict: direct/authenticated proxy -> validated identity -> policy layers ->
deny/rate/payload controls -> backend aliases -> response hardening/events.
Separately depict authenticated admin control -> preview/approval -> scoped
state operation or DG reconcile -> readback/result/audit.

Distinguish transient tables from configuration DGs and observed NAT identity
from individual users. Show proposed capabilities as proposed until tested.
Use synthetic examples; no external upload of customer data or artwork
without approval for that workflow.

### Required final deliverables

- Approved spec/decisions, current STATE and immutable session SBAR.
- Source, synthetic policy examples and tests.
- Acceptance-to-test-to-evidence map; exact complete PyST command/results.
- Separate authorized device/backend/SIEM/performance/HA/rollback evidence.
- AS-BUILT checklist including approval, snapshot, apply, verify and cleanup.
- Approved infographic and documentation links.
- Final branch/commit, review disposition and explicit blockers.

## Validation and lessons

Design documentation only. No new tests, Mac PyST execution, device queries,
SMTP delivery, deployment or v0.4.x implementation occurred.
Before commit: inspect staged public content, links and whitespace.

Preserve existing lessons: commit coherent validated phases before release
manipulation; STATE is not a substitute for immutable session evidence.
No local commit authorizes a public push.

## Publication redaction follow-up

Owner approved masking IPv4 first-two-octet identifiers in the feature branch.
Restricted originals were preserved outside Git. Existing redactor ran with a
reviewed [JSON ruleset](../../redactor-rules.public-docs.json), first dry-run then
apply to STATE and two older session publication copies.

Fourteen address occurrences were masked. Fixture checks preserved v0.3.8.1,
invalid octets, IPv6, loopback and documentation examples; CIDR/port suffixes
were retained. Exact output comparison established that only the selected IPv4
substitutions occurred before the explanatory documentation additions.

This changes public display identifiers, not historical conclusions.
No source/fixture/device changes, complete privacy scrub or history rewrite.
The [protocol](../../PROTOCOL.md#public-documentation-redaction) now records the
owner-approved exception and wrap procedure. No automatic hook was installed.

On 261214 the owner approved consistent synthetic aliases in STATE and four
historical session publication copies, plus synthetic examples in the README,
testing guide, curl guide and barrage-script usage. Script target-selection
logic was not changed. The owner chose to retain the feature commits and defer
squashing until release. Existing public history remains unchanged; a future
squash alone cannot erase identifiers already present in that history.
