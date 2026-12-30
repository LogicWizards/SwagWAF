# Overnight wrap verification

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Preserve the overnight results and verify the scoped local wrap.
# CREATED:  261228 BY: Joe Negron - LogicWizards
# UPDATED:  261228 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Final runtime summary retained

- Original exact-candidate Windows suite: **97 passed, one failed, five skipped; exit 1**, including all 79 passing iRule stubs. The snapshot assertion remains open.
- Last focused test-code validation: **13 passed, zero failed, five live skips; exit 0**, at 08:44 UTC. All five live cases passed only inside the synthetic complete-flow test.
- Actual canary: one anonymous GET returned 200 without the build marker; **preflight ERROR/BLOCKED**, zero test methods and no payloads. No live acceptance result is promoted by this wrap.

| Relation | Evidence |
|---|---|
| Source, exact full-run command and all discovered IDs | [Original Windows record](../261228-ADM01-Windows-Regression/TESTING.md) |
| Changed-test command, live stop and restricted receipts | [Canary test record](../261228-ADM01-Canary-Tests/TESTING.md) |
| Next-session bootstrap and boundaries | [README.md](README.md) |

## Wrap procedure

Use the assigned `ADM01.QA` terminal throughout. Verify the branch is `bugfix/261228-canary-tests`, compare the two changed Python files to the final saved SHA-256 receipt, and validate the session Markdown with the existing header/redactor/link/whitespace checks. No runtime suite or live request needs repeating if those code bytes are unchanged.

The final focused receipt records:

| File | SHA-256 |
|---|---|
| `tests/python/test_post_deploy.py` | `e1d3aefdab2e2753ecb00503020640ccba5eb4620e2c5188e176cbc2d3ea24e5` |
| `tests/python/test_post_deploy_client.py` | `551d531dbe057e55db4d3f7ce6747e786242d906f4f48ca25b7d185aa1fb31bc` |

Stage only the 13 known session/test/status/evidence files. Verify the staged path list, run the staged whitespace check, and commit locally with `Agent-Designation: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF` and the required co-author trailer. Do not bypass hooks. Verify the new commit and clean assigned worktree afterward; update the global board with that exact commit. No push or merge is part of this procedure.

The new wrap documentation and current status links do not change the frozen runtime evidence. Existing public-document redaction rules are limited checks, not a complete secret scan. Raw workstation-specific/target/credential evidence is not staged. If validation, identity, staging, hooks or commit reports an issue, stop and ask for direction.
