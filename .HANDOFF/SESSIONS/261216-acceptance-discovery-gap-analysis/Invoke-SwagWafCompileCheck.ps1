# ------------------------------------------------------------------------------------------------
#    SCRIPT:  Invoke-SwagWafCompileCheck.ps1
# ------------------------------------------------------------------------------------------------
#   PURPOSE:  Compile-check the SwagWAF iRule (any git ref) on the F5QA STANDBY unit, with controls.
#  ABSTRACT:  Verify mode (default): tmsh "load sys config merge file X verify" - nothing is created.
#             Create mode: POST the rule to the standby, read the compile result, DELETE it.
#             Create mode refuses when the device group has autoSync on (unless -AllowAutoSync).
#             Never runs a config-sync. Result JSON: case, verdict, device output.
#   CREATED:  261217  BY: Claude(opus)::Copilot-SDK.VSCode::SwagWAF QA acceptance
# ARCHITECT:  Joe Negron - wwwizards
#     USAGE:  pwsh -File Invoke-SwagWafCompileCheck.ps1 [-Ref origin/feature/v0.4-policy-control] [-Mode Verify|Create]
# ------------------------------------------------------------------------------------------------
param(
    [string]$Ref = 'HEAD',
    [ValidateSet('Verify', 'Create')][string]$Mode = 'Verify',
    [string]$CredentialTarget = 'A2M8/vault/F5QA_ADMIN',
    [string]$Cluster = 'QA',
    [string]$ConfigPath = 'D:\PROJECTS\automation\F5\config\config.json',
    [string]$RepoPath = 'D:\PROJECTS\wwwizards\SwagWAF',
    [string]$IRulePath = 'src/iRule-SwagWAF.tcl',
    [string]$ResultDir = 'c:\Users\a-jnegron9\.copilot\session-state\bfe97d9b-5122-4700-ad56-798fe960250a\files\compile-check',
    [switch]$AllowAutoSync,
    [switch]$SkipControls,
    [string[]]$ProbeFile = @()   # extra cases (bisecting); expect INFO
)
$ErrorActionPreference = 'Stop'
. 'D:\PROJECTS\wwwizards\A2M8-Core\WindowsCredentialManager.ps1'

$stamp = Get-Date -Format 'yyMMdd-HHmmss'
New-Item -ItemType Directory -Force $ResultDir | Out-Null
$resultPath = Join-Path $ResultDir "compile-check-$stamp.json"
$result = [ordered]@{ started = (Get-Date).ToString('s'); mode = $Mode; ref = $Ref; commit = $null; sha256 = $null
    host = $null; role = $null; autoSync = $null; syncBefore = $null; syncAfter = $null; cases = @(); verdict = 'NOT-RUN'; error = $null }

function Save-Result { $result.finished = (Get-Date).ToString('s'); $result | ConvertTo-Json -Depth 6 | Set-Content $resultPath }

$script:token = $null
function Invoke-F5 {
    param([string]$Method = 'GET', [string]$Path, $Body, [byte[]]$Bytes, [hashtable]$Extra = @{})
    $h = @{ 'X-F5-Auth-Token' = $script:token } + $Extra
    $p = @{ Method = $Method; Uri = "https://$($script:f5)$Path"; Headers = $h; SkipCertificateCheck = $true; SkipHeaderValidation = $true; SkipHttpErrorCheck = $true }
    if ($Bytes) { $p.Body = $Bytes; $p.ContentType = 'application/octet-stream' }
    elseif ($null -ne $Body) { $p.Body = ($Body | ConvertTo-Json -Depth 6 -Compress); $p.ContentType = 'application/json' }
    $r = Invoke-WebRequest @p
    [pscustomobject]@{ Status = [int]$r.StatusCode; Text = [string]$r.Content }
}
function Invoke-Bash([string]$cmd) {
    $r = Invoke-F5 -Method POST -Path '/mgmt/tm/util/bash' -Body @{ command = 'run'; utilCmdArgs = "-c '$cmd'" }
    if ($r.Status -ne 200) { throw "util/bash HTTP $($r.Status): $($r.Text)" }
    ($r.Text | ConvertFrom-Json).commandResult
}
function Get-SyncStatus {
    $r = Invoke-F5 -Path '/mgmt/tm/cm/sync-status'
    ([regex]::Matches($r.Text, '"(?:status|summary|color)":\{"description":"([^"]*)"') | ForEach-Object { $_.Groups[1].Value }) -join ' | '
}

$controls = [ordered]@{
    'syntax-error'    = @{ expect = 'FAIL'; body = "when HTTP_REQUEST {`n    if { 1 {`n        log local0. `"unbalanced`"`n}" }
    'unknown-command' = @{ expect = 'INFO'; body = "when HTTP_REQUEST {`n    qa_probe_not_a_command 1`n}" }
    'dict-probe'      = @{ expect = 'INFO'; body = "when HTTP_REQUEST {`n    set qa_probe [dict create a 1]`n    log local0. `"qa_probe=[dict get `$qa_probe a]`"`n}" }
    'positive'        = @{ expect = 'PASS'; body = "when HTTP_REQUEST {`n    log local0. `"qa_probe ok`"`n}" }
}

try {
    # Candidate straight from the git blob (LF), not the autocrlf working copy (QA review R-2).
    Push-Location $RepoPath
    try {
        git fetch --quiet origin 2>$null
        $result.commit = (git rev-parse $Ref).Trim()
        $tmp = New-TemporaryFile
        cmd /c "git show $($result.commit):$IRulePath > `"$tmp`""
        if ($LASTEXITCODE) { throw "git show failed for $Ref" }
        $candidate = [IO.File]::ReadAllText($tmp, [Text.UTF8Encoding]::new($false))
        $result.sha256 = (Get-FileHash $tmp -Algorithm SHA256).Hash.ToLower()
        Remove-Item $tmp
    } finally { Pop-Location }

    $cfg = (Get-Content $ConfigPath -Raw | ConvertFrom-Json).CLUSTER_CONFIG.$Cluster
    $user, $pw = [A2M8.WindowsCredentialManager]::Read($CredentialTarget)

    # Find the STANDBY unit; refuse if none.
    foreach ($node in @($cfg.PRIMARY, $cfg.SECONDARY)) {
        $script:f5 = $node.ADDRESS
        $login = Invoke-RestMethod -Method POST -Uri "https://$($node.ADDRESS)/mgmt/shared/authn/login" -SkipCertificateCheck -ContentType 'application/json' `
            -Body (@{ username = $user; password = $pw; loginProviderName = 'tmos' } | ConvertTo-Json)
        $script:token = $login.token.token
        $fs = (Invoke-F5 -Path '/mgmt/tm/cm/failover-status').Text
        $role = if ($fs -match '"status":\{"description":"([A-Z ]+)"') { $Matches[1] } else { 'UNKNOWN' }
        if ($role -eq 'STANDBY') { $result.host = $node.NAME; $result.role = $role; break }
        Invoke-F5 -Method DELETE -Path "/mgmt/shared/authz/tokens/$($script:token)" | Out-Null
        $script:token = $null
    }
    $pw = $null
    if (-not $script:token) { throw "No STANDBY unit found in cluster $Cluster - refusing." }

    $dg = (Invoke-F5 -Path '/mgmt/tm/cm/device-group?$select=name,type,autoSync').Text | ConvertFrom-Json
    $result.autoSync = @($dg.items | Where-Object type -eq 'sync-failover' | ForEach-Object { "$($_.name)=$($_.autoSync)" })
    if ($Mode -eq 'Create' -and ($result.autoSync -match '=enabled') -and -not $AllowAutoSync) {
        throw "autoSync is enabled ($($result.autoSync -join ', ')); Create mode would push to the active unit. Use Verify, or -AllowAutoSync."
    }
    $result.syncBefore = Get-SyncStatus

    $cases = [ordered]@{}
    if (-not $SkipControls) { foreach ($k in $controls.Keys) { $cases[$k] = $controls[$k] } }
    foreach ($pf in ($ProbeFile -split ',' | Where-Object { $_ })) { $cases[[IO.Path]::GetFileNameWithoutExtension($pf)] = @{ expect = 'INFO'; body = [IO.File]::ReadAllText($pf).TrimEnd() } }
    $cases['candidate'] = @{ expect = 'PASS'; body = $candidate.TrimEnd() }

    foreach ($name in $cases.Keys) {
        $case = $cases[$name]
        $rule = "qa_cc_$($stamp -replace '-','_')_$($name -replace '-','_')"
        $row = [ordered]@{ case = $name; rule = $rule; expect = $case.expect; compiled = $null; verdict = $null; output = $null; leftover = $false }
        if ($Mode -eq 'Verify') {
            $file = "$rule.scf"
            $bytes = [Text.UTF8Encoding]::new($false).GetBytes("ltm rule /Common/$rule {`n$($case.body)`n}`n")
            $up = Invoke-F5 -Method POST -Path "/mgmt/shared/file-transfer/uploads/$file" -Bytes $bytes -Extra @{ 'Content-Range' = "0-$($bytes.Length - 1)/$($bytes.Length)" }
            if ($up.Status -ne 200) { throw "Upload HTTP $($up.Status): $($up.Text)" }
            # tmsh only loads from whitelisted paths (not the REST upload dir), so stage in /var/tmp.
            $out = Invoke-Bash "cp /var/config/rest/downloads/$file /var/tmp/$file && tmsh load sys config merge file /var/tmp/$file verify 2>&1; echo RC=`$?; rm -f /var/tmp/$file"
            $row.output = $out
            if ($out -notmatch 'RC=\d+\s*$') { throw "Verify command did not return an exit code for $name`: $out" }
            $row.compiled = $out -match 'RC=0\s*$'
            $cleanup = Invoke-F5 -Method POST -Path '/mgmt/tm/util/unix-rm' -Body @{ command = 'run'; utilCmdArgs = "/var/config/rest/downloads/$file" }
            if ($cleanup.Status -ne 200) { throw "Upload cleanup failed for $file`: HTTP $($cleanup.Status): $($cleanup.Text)" }
        } else {
            $r = Invoke-F5 -Method POST -Path '/mgmt/tm/ltm/rule' -Body @{ name = $rule; partition = 'Common'; apiAnonymous = $case.body }
            $row.output = $r.Text
            $row.compiled = $r.Status -eq 200
        }
        # Proof nothing persisted (Verify) / cleanup (Create).
        $readback = Invoke-F5 -Path "/mgmt/tm/ltm/rule/~Common~$rule"
        if ($readback.Status -eq 200) {
            if ($Mode -eq 'Verify') { throw "Verify unexpectedly left rule /Common/$rule; manual investigation required." }
            $deleted = Invoke-F5 -Method DELETE -Path "/mgmt/tm/ltm/rule/~Common~$rule"
            if ($deleted.Status -notin @(200, 202, 204)) { throw "Rule cleanup failed for /Common/$rule`: HTTP $($deleted.Status): $($deleted.Text)" }
            $afterDelete = Invoke-F5 -Path "/mgmt/tm/ltm/rule/~Common~$rule"
            if ($afterDelete.Status -ne 404) { throw "Could not verify deletion of /Common/$rule`: HTTP $($afterDelete.Status)." }
        } elseif ($readback.Status -ne 404) {
            throw "Could not verify absence of /Common/$rule`: HTTP $($readback.Status): $($readback.Text)"
        }
        $row.verdict = switch ($case.expect) {
            'PASS' { if ($row.compiled) { 'PASS' } else { 'FAIL' } }
            'FAIL' { if ($row.compiled) { 'FAIL' } else { 'PASS' } }
            default { if ($row.compiled) { 'ACCEPTED' } else { 'REJECTED' } }
        }
        $result.cases += [pscustomobject]$row
        Save-Result
    }
    $result.syncAfter = Get-SyncStatus

    $ctrl = @($result.cases | Where-Object case -in 'syntax-error', 'positive')
    $cand = $result.cases | Where-Object case -eq 'candidate'
    $result.verdict = if ($ctrl | Where-Object verdict -ne 'PASS') { 'BLOCKED (controls failed - device check not trustworthy)' }
                      elseif ($result.cases | Where-Object leftover) { 'FAIL (verify left a rule behind - removed)' }
                      else { $cand.verdict }
} catch {
    $result.error = $_.Exception.Message
    $result.verdict = 'BLOCKED'
} finally {
    if ($script:token) { try { Invoke-F5 -Method DELETE -Path "/mgmt/shared/authz/tokens/$($script:token)" | Out-Null } catch {} }
    Save-Result
    Write-Host "Verdict: $($result.verdict)  ->  $resultPath"
}
