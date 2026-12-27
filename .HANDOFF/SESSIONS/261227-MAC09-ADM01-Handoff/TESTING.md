# SwagWAF v0.4.1 handoff test record

```
# --------------------------------------------------------------------------
# NOTES:    TESTING.md
# --------------------------------------------------------------------------
# ABSTRACT: Post-commit offline regression evidence and untested boundaries.
# CREATED:  261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF
# UPDATED:  261227 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - record candidate regression
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

| Related | Document |
|---|---|
| Tester instructions | [AutoExec.Bot.md](AutoExec.Bot.md) |
| Session context | [README.md](README.md) |
| Detailed device evidence | [Device cases and AS-BUILT](../../../docs/testing-v04-device.md) |

## Candidate regression

On macOS, the authorized BASHER terminal ran the registered PyST v0.1.4 runtime against clean committed `486d1840a05b8181dfcf0731081c177bc23be937`. Python 3.14.3 and Tcl 9.0.3 were recorded in the previous session but were not independently rechecked during this run:

```sh
env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
```

Result: **103 discovered, 98 passed, zero failed, five skipped; exit 0**. Git status was clean before and after the run. The committed and working iRule source SHA-256 was `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. Subsequent remote `dev` commit `8ac95c52fe0f9100ea2b0b94b7305a5b8b282d33` had no tracked-content differences from `486d184`; the suite was not rerun at `8ac95c52`.

The five skips are the cases in [test_post_deploy.py](../../../tests/python/test_post_deploy.py). They require an approved target and security-test opt-in; the medium-risk case also requires the optional pattern data group. The tests issue POST requests to `/v1/chat/completions`; the observed anonymous IIS `GET /` does not prove that endpoint or its expected policy outcomes exist.

No Windows regression, effective Windows ACL validation, candidate appliance compile, traffic, HA, SIEM, rollback, independent review or visual approval is claimed by this record. The local Tcl mocks do not establish device semantics. See [AutoExec.Bot.md](AutoExec.Bot.md) for owner authorization and the required QA return.

## Handoff checks

The existing Markdown header validator and public-document redactor APIs were run against the five session, state and board documents using the public rules with base configuration disabled: no header errors or replacements. Relative file targets in the three new session documents exist. This redactor ruleset is not a complete privacy scan.
