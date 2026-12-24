# ADM01 regression recheck: testing

```text
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261219-ADM01-Regression-Recheck/TESTING.md
# ABSTRACT: Windows offline regression of published delivery commit.
# CREATED:  261219 BY: Copilot-SDK.VSCode - LogicWizards
# VERSION:  0.4.0.3
# STATUS:   ONE FAILURE - TARGET CHECKS NOT RUN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Recheck | [README.md](README.md) |
| Earlier Windows evidence | [Previous TESTING.md](../261219-ADM01-v041-Review/TESTING.md) |

## Result

On 261219, `python <ipscan>\pyst.py -v --no-spinner` ran from the isolated Windows worktree on published commit `08aac8a1ab19440252dde06bdc3acc990606faa2`. Python was 3.14.11, Tcl was 8.6.18 and PyST was 0.1.4. Device-test switches and `PYST_MODE` were unset; Python bytecode writes were disabled.

**81 discovered: 75 passed, one failed, five skipped; exit 1.** All 57 iRule Tcl-stub tests passed. The failure was `test_apply_snapshots_then_mutates_once_then_reads_back`: expected POSIX mode `0o600`, observed `0o666`. The effective Windows ACL remains unverified. The five post-deploy tests were skipped without an approved target.

The Windows checkout SHA-256 for `src/iRule-SwagWAF.tcl` was `20f7de54fecb6b2486eb2e3c13580ef13cd3c72a32ba5e28a9a694cadad87ba2` before and after the run. The previously verified LF Git-blob SHA-256 is `49b8b18f40d87db9f71522a3e3b8175535986f438ee58ef0102591a263747985`. No target, runtime, high-availability, SIEM or deployment checks were run.
