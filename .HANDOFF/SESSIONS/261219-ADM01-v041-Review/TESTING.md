# ADM01 v0.4.1 checkpoint: testing

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-v041-Review/TESTING.md
# ABSTRACT: Offline Windows regression and source identity for the QA cycle.
# CREATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards
# VERSION:  0.4.0.3
# STATUS:   ONE FAILURE - TARGET CHECKS NOT RUN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Review | [README.md](README.md) |
| Delivery actions | [FEEDBACK.md](FEEDBACK.md) |
| Prior MAC-09 results | [MAC-09 TESTING.md](../261218-MAC09-iRule-Timers/TESTING.md) |

## Full offline regression

On 261219, from the isolated Windows worktree, PyST 0.1.4 ran using Python 3.14.11 and Tcl 8.6.18. `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS`, and `PYST_MODE` were unset; Python bytecode writes were disabled. Command: `python <ipscan>\pyst.py -v --no-spinner` for the published candidate, followed by `python <ipscan>\pyst.py --no-spinner` after the header-only version bump.

| Source | Discovered | Passed | Failed | Skipped | Exit |
|---|---:|---:|---:|---:|---:|
| Published commit `08aac8a` | 81 | 75 | 1 | 5 | 1 |
| Local header-only `0.4.0.3` checkpoint | 81 | 75 | 1 | 5 | 1 |

All 57 iRule Tcl-stub tests passed in both runs. The five skipped cases require separately authorized post-deploy testing. The failure in `test_apply_snapshots_then_mutates_once_then_reads_back` expected mode `0o600` and observed `0o666`; these POSIX-style bits do not establish the effective Windows access-control list. No ACL or source fix was made.

## Source identity

| Source | Git-normalized SHA-256 | Windows checkout SHA-256 |
|---|---|---|
| `08aac8a` | `49b8b18f40d87db9f71522a3e3b8175535986f438ee58ef0102591a263747985` | `20f7de54fecb6b2486eb2e3c13580ef13cd3c72a32ba5e28a9a694cadad87ba2` |
| Header-only `0.4.0.3` | `f6f38439a6da59ffbacc2037f0cd46114e4e9c363c3c131656f2e24893218b72` | `1789255f073716b6614f00d5b23fef27644fb06e566e02c30ecd61819d6c473f` |

The checkout uses CRLF while the published Git blob uses LF; normalizing the unmodified checkout to LF reproduced the published blob byte-for-byte. The checkout SHA-256 was unchanged before and after each run. The incremented source differs from the published candidate only in the version and update header lines. No target interaction, compile, device runtime, actual access-control verification, or deployment was performed.

## Documentation and compatibility checks

The public-document redactor dry-run reported zero replacements in the two updated master handoff documents and all three review records. `git diff --check` reported no whitespace errors. The bumped iRule is ASCII-only; a source text search found no `dict`, `lmap`, or `{*}` token. These checks do not replace compilation on the target.
