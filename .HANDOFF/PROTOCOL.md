# Protocol: SwagWAF Context Continuity

```
# --------------------------------------------------------------------------
# CONFIG:   PROTOCOL.md
# --------------------------------------------------------------------------
# ABSTRACT: Project-local 5-Star handoff rules for SwagWAF, version-pinned
#     to the upstream protocol with documented local adaptations.
# CREATED:  260518 BY: JN
# UPDATED:  260730 BY: JN
# UPDATED:  261213 BY: Copilot-SDK.VSCode::SwagWAF - public-document redaction
# UPDATED:  261214 BY: Joe Negron - LogicWizards
# VERSION:  0.3.8
# TARGET:   SwagWAF v0.4.x (draft)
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

## Local Adaptations

1. No repo-local `AGENTS.md` is maintained. Project truth lives in `.HANDOFF/`; workspace
   safety and file conventions are inherited when available.
2. `ROADMAP.md` is an additional permanent context file because policy automation spans
   multiple releases and ownership boundaries.
3. The existing flat `STATE.md` path is retained to avoid a migration during active QA.
4. Session records use `SESSIONS/YYMMDD-<slug>/README.md` for GitHub preview.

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
