#requires -Version 7.4
# --------------------------------------------------------------------------
# SCRIPT: Invoke-SwagWafDeployment.ps1
# ABSTRACT: Standalone SwagWAF planning and explicit REST or SSH deployment.
# PURPOSE: Create candidate-bound plans and guard experimental live actions.
# USAGE: See deploy\README.md for action-specific requirements and limitations.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 270102 BY: Joe Negron - LogicWizards - REST transport with Apply/Restore
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# ARCHITECT: JN
# TECHLEAD: JN
# VERSION: 0.2.0
# --------------------------------------------------------------------------
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Discover', 'Plan', 'Preflight', 'Apply', 'Verify', 'Restore')][string]$Action,
    [string]$LibraryPath = (Join-Path $PSScriptRoot 'Functions-F5API-Libs-v0.4.ps1'),
    [string]$StatePath,
    [string]$PlanPath,
    [string]$ChangesPath,
    [string]$CheckpointPath,
    [string]$ExpectedPlanId,
    [string]$Repository,
    [ValidatePattern('^[a-f0-9]{40}$')][string]$Commit,
    [int]$AttachIndex = -1,
    [string]$ReplaceRule,
    [string]$HostName,
    [ValidatePattern('^SHA256:[A-Za-z0-9+/]{43}$')][string]$HostKey,
    [string]$Vip,
    [string]$Rule,
    [pscredential]$Credential,
    [string]$CredentialHelper,
    [string]$CredentialTarget,
    [ValidateSet('Rest', 'Ssh')][string]$Transport = 'Rest',
    [switch]$EnableExperimentalLiveTransport
)
$ErrorActionPreference = 'Stop'
$candidateHash = '6fd53a692c6c3cf4b025639597de9fa5b44d5fa92427accfb4a98e127f3e7df7'
$pin = 'e7eb76f87a6adbc4982dcadf71df7319b06e1dbc652914fecd8c66acb389c5e0'
if (-not (Test-Path -LiteralPath $LibraryPath -PathType Leaf)) { throw 'Pinned F5 library is missing. Build the standalone package first.' }
if ((Get-FileHash -LiteralPath $LibraryPath -Algorithm SHA256).Hash -ine $pin) { throw 'F5 library SHA-256 does not match the pinned dependency.' }
. $LibraryPath

function Require-Value([object]$Value, [string]$Name) {
    if ($null -eq $Value -or [string]::IsNullOrWhiteSpace([string]$Value)) { throw "$Name is required for $Action." }
}
function Read-JsonObject([string]$Path) {
    Require-Value $Path 'Input path'
    $item = Get-Item -LiteralPath $Path -ErrorAction Stop
    if ($item.Length -gt 1048576) { throw 'Input exceeds the one MiB bound.' }
    $value = Get-Content -LiteralPath $Path -Raw -ErrorAction Stop | ConvertFrom-Json -AsHashtable -ErrorAction Stop
    if ($value -isnot [System.Collections.IDictionary]) { throw 'Input must be a JSON object.' }
    $value
}
function Save-Protected([string]$Path, [System.Collections.IDictionary]$Value) {
    Require-Value $Path 'Protected output path'
    $null = New-F5ObjectCheckpoint $Path (ConvertTo-F5ObjectCanonicalJson $Value)
}
function Get-ApprovedCredential {
    if ($Credential -and ($CredentialHelper -or $CredentialTarget)) { throw 'Choose either PSCredential or the explicit Windows credential provider.' }
    if ($Credential) { return $Credential }
    if ($CredentialHelper -or $CredentialTarget) {
        Require-Value $CredentialHelper 'CredentialHelper'
        Require-Value $CredentialTarget 'CredentialTarget'
        if (-not $IsWindows) { throw 'Windows Credential Manager is only supported on Windows.' }
        . $CredentialHelper
        $parts = [A2M8.WindowsCredentialManager]::Read($CredentialTarget)
        try {
            $secure = ConvertTo-SecureString $parts[1] -AsPlainText -Force
            return [pscredential]::new($parts[0], $secure)
        } finally { $parts = $null; $secure = $null }
    }
    throw 'Supply a PSCredential in memory or an explicit Windows Credential Manager helper and target.'
}
function Connect-Adapter([string]$Target, [string]$Virtual, [string]$CandidateRule) {
    Require-Value $HostName 'HostName'
    if ($Transport -eq 'Ssh') { Require-Value $HostKey 'HostKey' }
    if ($Target -cne "https://$HostName") { throw 'HostName must exactly match the approved plan target.' }
    $credentialValue = Get-ApprovedCredential
    try {
        $connection = if ($Transport -eq 'Ssh') {
            New-F5SshConnection -HostName $HostName -HostKey $HostKey -Credential $credentialValue
        } else { New-F5RestConnection -HostName $HostName -Credential $credentialValue }
    }
    finally { $credentialValue = $null }
    try {
        $factory = "New-F5${Transport}ObjectAdapter"
        $adapter = & $factory -Connection $connection -Vip $Virtual -Rule $CandidateRule
        @{ connection = $connection; adapter = $adapter }
    } catch { $connection.client.Dispose(); throw }
}

if ($Action -eq 'Plan') {
    Require-Value $Repository 'Repository'
    Require-Value $Commit 'Commit'
    Require-Value $ChangesPath 'ChangesPath'
    Require-Value $PlanPath 'PlanPath'
    if ($AttachIndex -lt 0) { throw 'AttachIndex must explicitly identify the intended slot.' }
    $state = Read-JsonObject $StatePath
    $changes = Read-JsonObject $ChangesPath
    if (@($state.vip.rules).Count -gt 0 -and -not $ReplaceRule -and $state.rule.name -cnotin $state.vip.rules) {
        throw 'An existing attachment requires an explicit replacement; insertion cannot prove absence of older enforcement.'
    }
    $allowed = @('canary_build_header', 'max_requests', 'window_ms', 'violation_threshold',
        'violation_window_seconds', 'block_seconds', 'settings_cache_ms', 'cross_vip_action')
    foreach ($key in $changes.Keys) {
        $value = $changes[$key]
        if ($key -cnotin $allowed -or $value -isnot [string]) { throw 'Only supported, non-deleting SwagWAF setting records are accepted.' }
        if ($key -eq 'canary_build_header' -and $value -cnotin @('0', '1')) { throw 'Marker setting must be 0 or 1.' }
        if ($key -eq 'cross_vip_action' -and $value -cne 'WARN_ONLY') { throw 'Only approved WARN_ONLY policy is supported.' }
        if ($key -cnotin @('canary_build_header', 'cross_vip_action') -and $value -cnotmatch '^[1-9][0-9]*$') {
            throw 'Numeric settings require positive integer strings.'
        }
    }
    $candidate = Get-F5GitCandidate -Repository $Repository -Commit $Commit -Path 'src/iRule-SwagWAF.tcl' `
        -ExpectedSha256 $candidateHash `
        -Revision '0.4.1-rc.261231.1' -Marker 'HTTP::header insert "X-SwagWAF-Build" "v0.4.1-rc.261231.1"'
    $args = @{ State = $state; Candidate = $candidate; RecordChanges = $changes; AttachIndex = $AttachIndex }
    if ($ReplaceRule) { $args.ReplaceRule = $ReplaceRule }
    $plan = New-F5ObjectPlan @args
    Save-Protected $PlanPath $plan
    @{ action = 'plan'; planId = $plan.id; candidate = $candidate.sha256
        scope = 'Protected local plan; no credentials or device access.' } | ConvertTo-Json -Compress
    return
}

if (-not $EnableExperimentalLiveTransport) {
    throw 'Live transport is experimental and not target-validated; explicitly opt in only after approved scope and review.'
}
if ($Action -in @('Apply', 'Restore') -and $Transport -eq 'Ssh') {
    throw 'Live mutation is disabled for SSH: that transport is not target-validated.'
}
if ($Action -eq 'Discover') {
    Require-Value $HostName 'HostName'
    Require-Value $Vip 'Vip'
    Require-Value $Rule 'Rule'
    Require-Value $StatePath 'StatePath'
    $session = Connect-Adapter "https://$HostName" $Vip $Rule
    try {
        $state = & $session.adapter.ReadState
        Save-Protected $StatePath $state
        @{ action = 'discover'; deviceId = $state.deviceId; vip = $state.vip.name
            ruleExists = $state.rule.exists; groupExists = $state.dataGroup.exists
            scope = 'Read-only object state; no write, sync, save or traffic.' } | ConvertTo-Json -Compress
    } finally { $session.connection.client.Dispose() }
    return
}

$plan = Read-JsonObject $PlanPath
Require-Value $ExpectedPlanId 'ExpectedPlanId'
Assert-F5ObjectPlan $plan $ExpectedPlanId
if ($plan.direction -cne 'apply' -or $plan.candidate.sha256 -cne $candidateHash -or
    -not $plan.after.rule.exists -or -not $plan.after.rule.source -or
    (Get-F5ObjectDigest $plan.after.rule.source) -cne $candidateHash) {
    throw 'The original apply plan must contain the exact approved candidate source.'
}
if ($Action -in @('Apply', 'Restore')) { Require-Value $CheckpointPath 'CheckpointPath' }
$session = Connect-Adapter $plan.before.target $plan.before.vip.name $plan.before.rule.name
try {
    if ($Action -eq 'Preflight') {
        Assert-F5ObjectReadback $plan.before (& $session.adapter.ReadState)
        $status = 'before-state-match'
        # iControl REST has no compile-only call; a rejected rule fails at create, before any attachment change.
        if ($session.adapter.VerifyRule) {
            & $session.adapter.VerifyRule $plan.after.rule
            Assert-F5ObjectReadback $plan.before (& $session.adapter.ReadState)
            $status = 'compiled-without-merge'
        }
        @{ action = 'preflight'; planId = $plan.id; status = $status
            scope = 'No running-configuration change; planned before-state unchanged.' } | ConvertTo-Json -Compress
    } elseif ($Action -eq 'Verify') {
        $current = & $session.adapter.ReadState
        Assert-F5ObjectReadback $plan.after $current -AllowPendingTransition
        @{ action = 'verify'; planId = $plan.id; status = 'object-readback-match'; syncState = $current.guard.syncState
            scope = 'Not HTTP marker, HA-pair or release acceptance.' } | ConvertTo-Json -Compress
    } elseif ($Action -eq 'Apply') {
        $result = Invoke-F5ObjectPlan -Plan $plan -ExpectedPlanId $ExpectedPlanId `
            -ReadState $session.adapter.ReadState -WriteObject $session.adapter.WriteObject -CheckpointPath $CheckpointPath
        $result | ConvertTo-Json -Depth 12 -Compress
    } else {
        $restore = New-F5ObjectRestorePlan -Plan $plan -CurrentState (& $session.adapter.ReadState)
        $result = Invoke-F5ObjectPlan -Plan $restore -ExpectedPlanId $restore.id `
            -ReadState $session.adapter.ReadState -WriteObject $session.adapter.WriteObject -CheckpointPath $CheckpointPath
        $result | ConvertTo-Json -Depth 12 -Compress
    }
} finally { $session.connection.client.Dispose() }
