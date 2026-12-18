# SwagWAF v0.4.1: data-group updater and HA config-sync, discovery and impact assessment

```
# --------------------------------------------------------------------------
# NOTES:  .HANDOFF/SESSIONS/261216-acceptance-discovery-gap-analysis/HA-SYNC-ASSESSMENT.md
# --------------------------------------------------------------------------
# ABSTRACT: Owner asked for discovery and an impact assessment before deciding
#     whether update-dg.py should stay report-only or may trigger config-sync.
# CREATED:  261217 BY: Joe Negron - LogicWizards
# UPDATED:  261217 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft), Acceptance-Criterion-11 [AC-11] data-group operations
# STAGE:    DISCOVERY (read-only source review; no device contact)
# --------------------------------------------------------------------------
```

## Question

Should `examples/data-groups/update-dg.py` (at `d222116`) keep reporting HA sync state only, or should it be allowed to trigger a config-sync behind an explicit flag? The owner deferred the decision pending this assessment.

## What the tool does today (verified from source)

- It writes one data group via iControl REST (`PUT` or `POST`), reads it back and compares, then makes one `GET /mgmt/tm/cm/sync-status`. If the status is `In Sync` or `Standalone`, it exits 0. Otherwise it exits 4 ("applied, sync not verified").
- It does not check sync state **before** writing, and it does not check whether the target is the active or standby unit.
- It does not identify the device group or its sync mode (manual or automatic).
- It does not save the configuration (`save sys config`) and never triggers `config-sync`.
- `parse_sync_status` reads the first entry's overall `status.description`. That is a device-wide summary, not per device group. Its JSON shape has only been checked against the `FakeBigIP` mock.

## Platform facts that drive the risk

These are standard BIG-IP HA behavior, but none has been verified against this fleet. The last column says how to confirm each one.

| # | Fact | Impact on the updater | Confirm by |
|---|------|----------------------|------------|
| H-1 | Config-sync is **device-group-wide**. It pushes every pending change on the source device, not just one object. | A "sync after my write" flag would also push any other unreviewed change pending on that unit, from any admin or tool. This is the main risk. | F5 docs; read-only `GET /mgmt/tm/cm/device-group` |
| H-2 | After any config write on a manual-sync pair, the status becomes `Changes Pending`. | On a manual-sync HA pair exit 4 is the **normal** outcome, not an error, which makes it a weak signal today. | Read-only sync-status on QA |
| H-3 | With automatic sync, propagation happens shortly after the write, not immediately. | A sync check immediately after the write can race auto-sync and report a false "not verified". | Device group `autoSync` field |
| H-4 | A write made on the **standby** is lost if someone later syncs from the active unit. Syncing from the standby pushes the standby's whole config to the active unit. | Writing to the wrong unit either silently reverts or pushes stale config. Either is worse than the write failing. | `GET /mgmt/tm/cm/failover-status` |
| H-5 | Running config and saved config are separate. Whether a REST write persists without `save sys config`, and whether auto-sync saves on the peer (`saveOnAutoSync`), must be confirmed. | A change can survive readback and sync, then vanish after a reload or reboot. | Device-group settings; F5 article for the TMOS version; QA only |
| H-6 | Block and violation state lives in the session `table`, which is runtime state, not config. Config-sync does not carry it. Whether it survives failover depends on mirroring. | Separate from the updater. It belongs to Acceptance-Criterion-14 [AC-14] target validation (HA, mirroring, rollback); don't fold it into this decision. | Test-14 in [testing-v04-device.md](../../../docs/testing-v04-device.md) |

## Options

| Option | What changes | Risk | Effort (rough) |
|--------|--------------|------|----------------|
| A. Report-only plus preflight **(recommended for v0.4.1)** | Before writing, read failover state, device group, sync mode and current sync status. Refuse (exit 1) if the unit is standby or the group already shows `Changes Pending` or an error, unless an explicit `--allow-pending` flag is given. After writing, report the exact `tmsh run cm config-sync to-group <group>` command for the operator. Separate exit 4 into "pending as expected" and "unexpected state". | Low. It stays read-only apart from the one write. | 4–8 bot-hours plus mock tests; real response shapes still need QA reads |
| B. Opt-in sync, `--sync-to-group <name>` | Everything in A, plus a sync only when the pre-write state was `In Sync`, the named group matches the discovered sync-failover group, and the unit is active. Then poll until `In Sync` or time out (exit 4). | Medium. A change by someone else between preflight and sync still rides along (H-1). Needs a QA proof of no collateral push. | A + 6–12 bot-hours plus QA device evidence |
| C. Depend on auto-sync | Document that the operator relies on the group's auto-sync, and poll instead of a single check. | It depends on per-fleet settings the tool doesn't control, and inherits H-5. | 2–4 bot-hours |

**Decision timing:** the owner decides after the read-only discovery below, not from this desk assessment. QA will re-present these options with the QA pair's real sync settings and status.

**Preliminary QA leaning (not yet a decision request):** A in v0.4.1, with B considered only on evidence. A removes the two silent-failure paths: writing to the standby (H-4) and writing onto an unclean group (H-1), without giving the tool fleet-wide power. B is a reasonable later addition, but only on evidence. Under A, Acceptance-Criterion-11 [AC-11] does not require the tool to sync. It requires a correct, honest report, so this choice doesn't block AC-11.

## Discovery still needed (read-only; needs owner approval of target and account)

1. `GET /mgmt/tm/cm/failover-status`, `/mgmt/tm/cm/sync-status` and `/mgmt/tm/cm/device-group?expandSubcollections=true` on the QA pair: the actual JSON shapes, group names, `autoSync`, `saveOnAutoSync`, `fullLoadOnSync`.
2. Which device group owns `/Common` data groups on each pair, and whether any pair uses more than one sync-failover group.
3. The TMOS version, and the F5 article on REST persistence for that version (H-5).
4. How this interacts with the owner's idea of splitting the QA standby into a lab unit: a split unit is effectively `Standalone`, so updater tests there prove the write path, not the sync path.

## Owner direction, 261217 11:32 (supersedes the open A/B/C question)

- **Policy:** SwagWAF tools never trigger config-sync programmatically. Sync happens only through the F5 console or one of our dashboards. Option B is dropped from SwagWAF. If sync triggering is ever built, it belongs in the A2M8-F5 toolkit or dashboard, not in `update-dg.py`. Option C (auto-sync) is a device setting, not a tool feature.
- **Rollout model:** blue/green cutover, then canary testing on an isolated VIP. This is consistent with Decision-5 (version-named candidate iRule, dark launch, one-VIP canary).
- **State reads:** reuse what we already collect instead of building a second collector. Enhance the A2M8 v0.4 PowerShell libs to work in dual mode: read from the collector data through an API call when available, otherwise make a live iControl REST call. The live call is acceptable as the cheap interim path, to be replaced when the A2M8-F5 toolkit dashboard exposes this data.

### What already exists (checked 261217, no device contact)

| Source | Already provides | Missing for the preflight |
|--------|------------------|---------------------------|
| BigIPReport collector (`data-collector\bigipreport.ps1`, failover/sync reads near line 1921) → `reports\json\loadbalancers.json` | Per unit: `active` (from failover `status`), failover `color`, sync `color`, `version`, `build`, `isonlydevice`. File was 2 minutes old when checked. | Device-group name and type, `autoSync`, `saveOnAutoSync`, `fullLoadOnSync`, sync status text (for example `Changes Pending`), last-sync time. |
| `automation\F5\pwsh\Functions-F5API-Libs-v0.4.ps1` `Get-FailoverStatus` (v0.3 identical) | Failover `color` only, by live REST call. Depends on a global `$apiHeaders`. | Explicit active/standby status, sync status, device-group settings, and a collector-data mode. |
| `examples\data-groups\update-dg.py` | Its own live read of `/mgmt/tm/cm/sync-status` after the write. | Pre-write checks. |

The collector snapshot informed this assessment; fleet-specific device details remain in restricted evidence.

### Caveats QA raises on this direction

1. **Freshness.** Collector data is fine for dashboards and planning, but a pre-write guard needs current state. Make the dual-mode read return the data's age. The updater should fall back to one live read when the data is older than a small limit (to be set), or always use a live read just before the write.
2. **Failover is a coarse rollback.** It reverts to the standby's last-synced config only while the change has not been synced. It also moves every VIP in that traffic group, and discards other people's unsynced changes. It drops runtime `table` state such as blocks and counters, unless mirroring covers it (H-6). Per-VIP rollback (point the canary VIP back to the previous iRule or data group) stays the primary path. Failover is the emergency hatch.
3. **Partitions do not isolate from config-sync.** An isolated partition limits who can change what, but its config still syncs with the device group. Isolation for canary purposes comes from the VIP, not the partition.
4. **Language boundary.** The updater is Python and the libs are PowerShell. An API or RPC endpoint keeps the updater language-neutral, which supports the dual-mode plan over calling the PowerShell module directly.

### Roadmap (owner, 261217 12:18; not v0.4.x): force-HA-sync with a safety backup

Option B returns later as a **force-HA-sync** feature in the A2M8-F5 toolkit, not in SwagWAF. Tracked in [LogicWizards/a2m8-f5 STATE](https://github.com/LogicWizards/a2m8-f5/blob/main/.HANDOFF/STATE.md#backlog) (to-be, local edit not yet pushed) as TL-15 (force-HA-sync), TL-16 (dashboard buttons) and TL-17 (collector gap). Before any sync it takes a backup:

- **UCS** (`tmsh save sys ucs <name>`): full archive for disaster recovery and system backup.
- **SCF** (`tmsh save sys config file <name>`, or `tmsh list` output): plain text, for audits, diffs, and moving settings between clusters or hardware.

QA notes for whoever builds it:

1. **Back up both units.** A config-sync overwrites the receiving unit, so a backup of only the sending unit can't restore the side that changed.
2. **UCS archives are sensitive.** They include private keys and the master key. Protect them with a passphrase (`passphrase` option), and don't commit or share them.
3. **Restoring a UCS to different hardware** needs the platform-migrate and no-license options.
4. **Don't promote with a whole SCF.** A full SCF includes device-specific items (self IPs, VLANs, hostname, routes). For QA → PROD promotion or PROD → QA cloning, export just the needed objects (iRule, data group, VS, pool) and rewrite partition and name references. A full SCF is still right for audits and diffs.

**Dashboard ideas (BigIPReport skin):**
- `[sync]` on the Devices tab.
- `[clone]` on the Virtual Servers tab.
- The same clone function, with a different argument, for the iRule and data-group listings in the existing detail popup.

These are the first **write** actions in a dashboard that's read-only today:
- The collector account is an auditor.
- Write actions need a separate write-capable credential, kept server-side.
- They need per-action RBAC using existing approved groups where possible, an audit log, and a confirmation showing the diff.

- Not a v0.4.2 deferral, and it doesn't block the next rounds. AC-11 (data-group operations) needs an honest report, not a sync.
- **Build:** a pre-write guard (refuse on standby or when the group isn't in sync; `--allow-pending` override). After the write, print the exact sync command for the operator. Keep the existing small live REST read as the interim source behind a replaceable state-reader function, so the toolkit API can replace it later.
- **Don't build:** any sync trigger, or a second inventory collector.
- Still waits for owner authorization together with the new test plan.
- **Remaining read-only discovery (needs approval):** device-group settings and sync status text, which the collector doesn't capture. Either extend the collector or v0.4 libs (A2M8-F5 toolkit work), or make one approved set of `GET` calls to the QA pair.
