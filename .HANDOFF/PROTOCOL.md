# Protocol: SwagWAF Context Continuity

```
# --------------------------------------------------------------------------
# CONFIG:   .HANDOFF/PROTOCOL.md
# --------------------------------------------------------------------------
# ABSTRACT: Project-local 5-Star handoff rules for SwagWAF, version-pinned
#     to the upstream protocol with documented local adaptations.
# CREATED:  260518 BY: JN
# UPDATED:  260730 BY: JN
# UPDATED:  261213 BY: Copilot-SDK.VSCode::SwagWAF - public-document redaction
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261218 BY: Copilot-SDK.VSCode - LogicWizards - ADM01 workflow and project instructions
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - compact handoffs and provenance
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Upstream

SwagWAF follows the 5-Star HANDOFF Protocol v0.5 maintained by `wwwizards/ai-labs`.
This file is the portable project summary; a cold-starting contributor must not require
access to the upstream private working tree.

## Project Context

Read these files at the start of substantive work:

| File | Purpose | Update cadence |
|---|---|---|
| `FEATURE.md` | Immutable project intent and boundaries | Write once |
| `SPEC.md` | Current acceptance criteria | Phase boundaries |
| `DESIGN.md` | Append-only architectural decisions | Decision changes |
| `ROADMAP.md` | Sequenced future delivery | Material reprioritization |
| `STATE.md` | Current branch, version, blockers, and next actions | Every handoff |
| `SESSIONS/*/README.md` | Immutable SBAR evidence | Once per session |
| `SESSIONS/*/TESTING.md` | Commands, results, skips, evidence limits and blocked checks | Each session, before review |

## Local Adaptations

1. The root `AGENTS.md` is the short, editor-agnostic agent entrypoint. Project truth and durable decisions live in `.HANDOFF/`; the root `TRESTLE-BOARD.md` is the project-specific active queue and handoff view.
2. `ROADMAP.md` is an additional permanent context file because policy automation spans
   multiple releases and ownership boundaries.
3. The existing flat `STATE.md` path is retained to avoid a migration during active QA.
4. Session records use `SESSIONS/YYMMDD-<STUB>-Title/README.md` for GitHub preview. Add `TESTING.md`, `ANALYSIS.md`, `FEEDBACK.md`, or other records where the work requires them.
5. Aim for 200–300 lines in core handoff files and put the current candidate, decisions, blockers, next actions and evidence links first. Use concise lists for human and bot navigation; retain detailed or historical evidence in linked session records. This is a target, not a hard cap or a substitute for reading necessary linked evidence.

## Agent provenance

- Record the current session's designation in the `UPDATED:` header of files changed in that session. The designation combines the owner's initials, host, toolkit/version, SDK/agent, available verified model information, terminal when relevant, and project; do not guess missing components.
- Each agent determines its own designation for its actual session, verifies available identifiers, and updates its associated user memory when authorized and appropriate. User memory is a convenience, not the source of truth; cold starts must be able to use the repository handoff.
- Put the designation in a `Agent-Designation:` commit trailer as well as any platform-required attribution. A `Co-authored-by:` trailer should use an actual contributor and an account-associated email only when verified; a fabricated UUID address is not proof of GitHub attribution. Never expose credentials or private email.
- Current MAC09 session designation: `JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF` (provided by the owner). Other agents must not reuse it as their own.

## Delivery workflow

- The project owner is the final authority. Agents collaborate on design, diagnosis, and deliverables; agent consensus does not replace owner approval.
- Work is organized by role: MAC09 owns implementation delivery; ADM01 owns independent QA, design-drift review, master handoff updates, and next-iteration feedback; GPT6 independently reviews each candidate version and updates the cheatsheet infographic.
- DISCOVER, DOCUMENT, DESIGN, and REVIEW sessions are short rounds: wrap and commit locally, then wait for owner review and approval before pushing.
- DIAGNOSE and DELIVER sessions are short rounds: wrap and push the scoped work. Keep review, device authorization, security testing, production changes, and deployment as separate gates.
- Subagents, supervised machine-learning sessions, and MVx experiments require explicit owner authorization for their goal and scope. Use a dated session, bounded objectives, named tools, evidence, and stop conditions. Use the HOBOTS and AutoExec.BOT bootstrapers and a dedicated terminal only when the approved experiment calls for them.
- Keep this handoff specific to SwagWAF. Search [SwagWAF issues](https://github.com/LogicWizards/SwagWAF/issues) before opening a sanitized issue. Follow [private reporting](../SECURITY.md) for sensitive findings. File tool issues in the owning remote; do not copy tool development history here.
- Only pivot to a fix when a finding blocks delivery and the owner (Wizard) explicitly approves. Use a dedicated `bugfix/<issue>-<slug>` branch, never `main`, `dev`, `qa` or `uat`. An issue is not fix authorization.
- Keep each commit scoped to its session and never include another contributor's unreviewed working-tree changes. Merge only by pull request. Deployment and tester authorization remain separate from publishing code.

## Delivery agent toolchain

| Tool | Use |
|---|---|
| [AI Labs Toolkit](https://github.com/wwwizards/ai-labs-toolkit) | Prefer `ai_labs_run` for shell commands both participants can watch. Call `ai_labs_init`, confirm the exact idle terminal with the owner, probe it and reuse it. On failure stop, reinitialize and reconcile the original command before proceeding. No silent fallback. |
| [Git](https://github.com/git/git) and [GitHub CLI](https://github.com/cli/cli) | Use `git --no-pager` and, in bash, `GH_PAGER=cat gh` to avoid interactive waits. Preserve exit status when piping output. |
| [PyST](https://github.com/wwwizards/pyst) | Standalone promotion repository, not the validated runtime. Use the registered working `ipscan/pyst.py` from the repository root; see [tests](../tests/README.md). Keep device switches unset for offline runs. |
| [Redactor](https://github.com/wwwizards/redactor) | Dry-run the public-document rules below on complete changed handoff files, including new session records. |
| [Markdown reflow check](https://github.com/wwwizards/ai-labs/blob/main/hooks/Check-MarkdownReflow.ps1) | Check only; inspect differences before applying any formatting. |

## Rules

- Do not state assumptions as facts; preserve command output or logs as evidence.
- Validate BIG-IP CLI syntax on the target TMOS version or against official F5 references.
- Do not invent tmsh modules for generic iRule `table` state.
- Do not edit immutable closed session records; correct current truth in `STATE.md` and
  append a new session record explaining the delta. The owner-approved publication
  redaction exception below changes identifiers only, not historical findings.
- Architectural reversals require a new decision in `DESIGN.md`; never silently delete
  the decision being superseded.
- Keep secrets out of chat, Git, data-group metadata, logs, and command arguments.

## SBAR

Each session record contains Situation, Background, Assessment, and Recommendation,
followed by artifacts, decisions, validation evidence, and lessons when applicable.

## Public Documentation Redaction

Before wrap/publication, inspect complete changed handoff documents, not only added
diff lines. Use the existing [redactor](https://github.com/wwwizards/redactor)
with [public-doc rules](redactor-rules.public-docs.json). The JSON format avoids an
optional YAML dependency; regex rules are the same mechanism.

```text
python <redactor.py> --input <document.md> --config <redactor-rules.public-docs.json> --no-base-config --plain-text --dry-run --stats
```

Review the dry-run before applying `--inplace` to explicitly approved documents.
Preserve restricted originals outside Git first. Never commit backups or local
customer-specific rules.

This ruleset masks the first two IPv4 octets as `A.B`, retaining the final two,
CIDR suffixes and ports. It excludes first-octet-zero versions, loopback,
documentation address ranges and the historical `1.2.3.4` spoofing example.
`A.B` values are display placeholders, not executable network addresses.
Other numeric version formats still require human review; regex shape alone
cannot establish whether a value is an address.

Owner-approved redaction of historical session publication copies may replace
identifiers without changing conclusions. Record the operation and validation
in a new/current session; do not silently reinterpret the original evidence.

Do not apply these rules to source, test fixtures or deployable configuration.
This IPv4 rule is not a complete privacy scan: separately inspect IPv6, hostnames,
usernames, metadata and secrets before public release. A future commit gate should
reject unexpected identifiers, not silently rewrite content.

## Stale-Handoff Signal

If an agent says "Now I can see the full picture" or an equivalent phrase, stop work,
identify what the handoff omitted or contradicted, update the relevant `.HANDOFF/`
documents, and produce a corrected handoff before continuing.
