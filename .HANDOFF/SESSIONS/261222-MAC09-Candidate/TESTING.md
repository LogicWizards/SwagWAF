# SwagWAF candidate test record

```
# --------------------------------------------------------------------------
# NOTES:    .HANDOFF/SESSIONS/261222-MAC09-Candidate/TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Candidate regression and evidence limitations.
# CREATED:  261222 BY: Joe Negron - LogicWizards
# UPDATED:  261222 BY: Joe Negron - LogicWizards
# VERSION:  0.4.1-rc.261222.1
# TARGET:   SwagWAF v0.4.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Relations

| Relation | Document |
|---|---|
| Candidate, proposal and tester return | [README.md](README.md) |
| Acceptance evidence | [Acceptance matrix](../../ACCEPTANCE-v0.4.x.md) |

## Evidence

The authorized BASHER terminal ran the registered PyST v0.1.4 iRule selection with the test target switches unset. Result: **61 passed, zero failed, zero skipped; exit 0**. It includes a controlled Tcl-stub reproduction of an existing block on VIP A being invisible when VIP B becomes blocked until A receives a blocked retry.

An initial full-suite command had a malformed shell quote and did not return through the named-terminal bridge. The owner interrupted BASHER and a subsequent benign probe confirmed the prompt recovered. The malformed attempt is not counted as a run.

After committing source and tests as `d779583b1a1e659fcbfe38b450842675555908ae`, the full suite was rerun on macOS with Python 3.14.3 and PyST 0.1.4:

```text
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
```

Result: **85 discovered, 80 passed, zero failed, five skipped; exit 0**. Git reported no changes to source or Python tests before the run. The working-file SHA-256 and the LF Git-blob SHA-256 both matched `cf81a7de0f73be1bbe194efa9ed2ccd5a96129f8610b6680ba86c1d5aed9511a`. The five skips require an authorized device; Tcl stubs and mocks are not appliance evidence.

ADM01's independently fetched [packet](https://github.com/LogicWizards/SwagWAF/blob/6543f85e1ddca67184e15065c18d1603c90d61ab/.HANDOFF/SESSIONS/261222-ADM01-Parallel-Delivery/README.md) reports Windows Python 3.14.11/PyST 0.1.4 on prior source `d47507b`: **84 discovered, 78 passed, one failed, five skipped; exit 1**. The snapshot POSIX-mode assertion failed; its protected temporary-directory DACL probe is not proof of effective privacy for arbitrary paths. ADM01 also reports the prior delivery documents passed a final limited redactor run; that does not cover this new packet.

The Markdown header validator passed the current state, acceptance matrix, device checklist and both new packet documents. An initial run exposed noncanonical fenced headers in the two new files; those headers were corrected and the check passed. The configured public-document redactor dry-run on those same five files reported zero replacements; its IPv4-oriented rules are not a complete privacy or secret scan. No canonical trestleboard was found in the macOS projects root or SwagWAF checkout, so no board was modified.
