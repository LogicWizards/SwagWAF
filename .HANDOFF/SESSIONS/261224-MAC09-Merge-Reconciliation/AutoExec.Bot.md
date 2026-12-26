# AutoExec: SwagWAF v0.4.1 independent regression handoff

```
# --------------------------------------------------------------------------
# NOTES:    AutoExec.Bot.md
# --------------------------------------------------------------------------
# ABSTRACT: Cold- or warm-start instructions for ADM01 regression and return.
# CREATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF
# UPDATED:  261224 BY: JN::MAC09.AI-Labs-Toolkit-v0.4.4::ghCopilot-SDK.VSCode.Fusion::BASHER.SwagWAF - initial handoff
# VERSION:  0.4.1-rc.261224.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
```

## Start here: identity and stop conditions

This is an instruction document, **not an authorization to run automation, access a BIG-IP, alter configuration or send traffic**. ADM01 performs independent QA; MAC09 owns implementation. Ask the owner for the exact approved operation and scope before any device access. Do not request secrets in chat. Preserve your own uncommitted work and use your own authorized terminal.

| Fact | Current evidence |
|---|---|
| Owner-merged base | `81611e56ccf074b49cb80230c5bdbc9b4fbec564` on `dev`; its committed iRule and tests contained conflict markers and are **not a testable release candidate**. |
| Reconciliation | Local branch `bugfix/v041-merged-conflict-reconciliation`; owner approved combining both sides. The reviewed final commit is **not yet available**. Do not fetch this branch as if it were published. |
| Working source | Revision `0.4.1-rc.261224.1`; opt-in header `X-SwagWAF-Build: v0.4.1-rc.261224.1`; SHA-256 `cec1b1cbfb1335bcceb5042aeea7d3f1973623346aa49d1e6d1af7ed4be39d2f`. |
| Local result | macOS: **103 discovered, 98 passed, zero failed, five device skips; exit 0**, Tcl stubs/mocks; [test record](TESTING.md). Not independent Windows or appliance evidence. |
| Earlier Windows finding | ADM01 reported a snapshot POSIX-mode assertion failure on older source; effective ACL privacy for arbitrary paths remains unverified. Do not weaken the assertion to get a green result. |
| Policy | `WARN_ONLY` is selected; `LOCAL_ONLY` and `GLOBAL` are supported alternatives, not authorization to change production policy. |
| Open release gates | Exact final-commit review; Windows regression/ACL; target compile/runtime/HA; SIEM, rollback, AS-BUILT, owner-approved visual; scoped control/reset and notifications remain unimplemented or unapproved. No acceptance or deployment is claimed. |

**First gate:** owner reviews the reconciliation, authorizes a commit and separately authorizes publication. MAC09 supplies the exact final commit and verifies its Git-blob SHA-256 and full post-commit test result. ADM01 then fetches that commit into a clean, isolated checkout and verifies commit, source hash, revision and marker. If any value differs, **BLOCKED**; obtain a newly frozen candidate, do not guess which identity is authoritative. A change to source requires a new marker and hash and another regression.

## Read in this order

1. [Session README](README.md) and [TESTING.md](TESTING.md): what changed, current evidence and limits.
2. [Acceptance-to-evidence matrix](../../ACCEPTANCE-v0.4.x.md): all criteria and remaining blockers; do not silently defer unfinished scope.
3. [Device test and AS-BUILT checklist](../../../docs/testing-v04-device.md): detailed pass criteria and full operator workflow.
4. [Bounded-discovery fixture](../../../examples/data-groups/README.md#bounded-cross-vip-discovery) and [historical canary commands](../261222-MAC09-Bounded-Discovery/README.md#executable-tester-and-owner-checklist). The historical packet's commit, hash, marker and status are **superseded**; use only its fixture and procedure with the newly frozen identity.
5. [Control and notification proposals](../261222-MAC09-Candidate/README.md#recommended-reset-and-control-contract): proposed, not implemented or approved.

## Offline independent regression

1. Record OS, Python and Tcl versions, PyST version and path, selected commit, source hash and clean checkout status. Compare the source bytes with the implementer's recorded Git blob, not an old working-copy hash; account for Windows line endings. On a clean checkout, this calculates the SHA-256 of Git's committed bytes:

   ```sh
   python -c "import hashlib,subprocess; print(hashlib.sha256(subprocess.check_output(['git','show','HEAD:src/iRule-SwagWAF.tcl'])).hexdigest())"
   ```

2. With `SWAGWAF_VIP`, `SWAGWAF_RUN_SECURITY_TESTS`, and `PYST_MODE` unset, invoke the registered PyST runtime from the repository root with no fuzzy selection; for example on macOS:

   ```sh
   env -u SWAGWAF_VIP -u SWAGWAF_RUN_SECURITY_TESTS -u PYST_MODE PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python /Users/jnegron9/DATA/miners/ipscan/pyst.py --no-spinner
   ```

   On Windows use the independently installed Python and registered PyST path with those variables removed from the process environment; do not assume the macOS paths exist. Record actual command, full discovered IDs, pass/fail/skip counts, exit status, interpreter, runner, Tcl version and commit. If the runner, Tcl, exact candidate or Windows ACL fixture is unavailable, record **BLOCKED**, not PASS.
3. Independently review merged source and tests: fixed violation/block expiry, non-touching lookups, no accidental state recreation, remaining `Retry-After`, invalid timers, discovery cap and error cleanup, preserved index behavior, preference/action logging and the expiry/discovery interaction. Tcl stubs are not target compatibility, concurrency, HA or device evidence. Arrange the separately assigned independent candidate review and visual review; don't infer either from your regression.
4. Investigate Windows snapshot failure and effective ACL using an owner-approved safe temporary destination. Record actual principals and effective access through approved Windows tooling, including cleanup. A synthetic directory ACL or POSIX permission bits alone do not prove privacy of arbitrary destinations. Do not put credentials, user-specific paths or restricted evidence in public documents.

## Manual device cases: separate production scope required

Before any access, assemble **one approved operator checklist**: change reference, approver, exact candidate and hash, HA pair/version, approved A/B canary and control VIPs, source and maximum request count, full participant inventory and consumers, effective settings, SIEM/backend observers, timestamps, stop limits, rollback owner, exact original source/attachments/group contents or confirmed absence, snapshots, restore verification and temporary privilege/fixture cleanup. Preview, approve and read back the exact diff. A production canary is the selected path; separate dark-launch or QA stages are not prerequisites.

Once separately authorized, use the [complete device cases and AS-BUILT](../../../docs/testing-v04-device.md#as-built-checklist). For cases without scripts, execute and record these observable checks; do not improvise a table-control endpoint:

| Case | Manual steps and expected result |
|---|---|
| Source and baseline | Compile/save only the approved source using the approved operator workflow; read back source, one enforcing attachment, groups and both HA members. Anonymous GET `/` returns 200 with exactly one opt-in build marker on each approved VIP; control remains unchanged. Marker is absent on iRule-generated 429 replies. |
| Existing-block discovery | Configure the approved synthetic fixture from the [prior checklist](../261222-MAC09-Bounded-Discovery/README.md#executable-tester-and-owner-checklist): A and B in the 32-or-fewer participant group, `WARN_ONLY`, and short isolated test limits. With an initially clean authorized client, create A's block using the stated 200/429/429 sequence; **do not retry A**. Create B's block the same way. Expect a warning naming A, B and client with `preference=WARN_ONLY` and `action=warn_only`; verify unrelated VIPs are not blocked by that preference. |
| Timers and repeat | Capture timestamped response headers and JSON; both 429 retry values must match. Retry around five seconds later and confirm a lower positive interval, then verify a clean response after the original block and rate windows plus measured uncertainty. Check violation expiry from the first violation on both rate and payload paths; neither retry nor discovery may renew local blocks. Mark uncertain timing BLOCKED. |
| Inventory and preferences | Under explicit additional authorization, test 32 and 33 entries, missing/empty, wrong-type, malformed and unreadable inventory; invalid inventory must not partially scan, must emit bounded `DISCOVERY_INCOMPLETE`, and existing local/index behavior remains. Exercise `LOCAL_ONLY` and `GLOBAL` only where their broader impact is explicitly approved. Test retry throttling, separate clients, omitted VIPs, concurrent expiry and changes; same-size inventory mutation and cross-key expiry remain race risks. |
| Identity, freshness and events | Verify direct spoof rejection and trusted-proxy `X-Client-IP`, backend aliases, VIP/source separation, exceptions and settings propagation. Correlate actual backend and SIEM receipt; sequential requests do not prove HTTP/2 stream isolation. Record HA mirroring and performance observations; the numerical performance budget was deferred, not passed. |
| Control and notifications | **BLOCKED** until design approval, implementation and authorization. Follow acceptance criteria; do not substitute a made-up iRule-table management interface or treat logs as proof of notification delivery. |
| Rollback and cleanup | Restore the saved source, attachment order and exact group/settings contents or absence through the approved lane. Read back both HA members, verify control and canary health, remove only approved fixtures/privileges and record residual transient state. Configuration snapshots do not restore runtime counters. |

Stop on mismatched source/readback, unexpected control changes, double enforcement, lost correlation, unsafe behavior or an ambiguous write. Reconcile ambiguous outcomes by readback; never blindly retry through a different transport. Record test time, inputs, expected and actual outcomes and restricted evidence references.

## Return to MAC09 and owner

Return one table: case, **PASS / FAIL / BLOCKED**, exact commit/hash/marker, OS and runner versions, command or approved manual procedure, timing, expected and observed result, evidence reference, review findings and disposition. Include Windows ACL evidence, untested and unscripted cases, production approvals and scope, SIEM/HA results, rollback, residual state and cleanup. Explicitly identify remaining control, notification, visual, review and release gates; a skipped test is not a pass.
