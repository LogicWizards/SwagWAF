#requires -Version 7.4
# --------------------------------------------------------------------------
# SCRIPT: Test-SwagWafStandalone.ps1
# ABSTRACT: Run standalone packaging and planning checks without device access.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 270102 BY: Joe Negron - LogicWizards - accept psst 0.6.x >= 0.6.2
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.1
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
[CmdletBinding()]
param([Parameter(Mandatory)][string]$ResultPath, [Parameter(Mandatory)][string]$F5Repository)
$ErrorActionPreference = 'Stop'
$oldInstall = $env:PSST_NO_AUTOINSTALL
$oldContext = $env:PSST_NETCTX
$oldRepository = $env:SWAGWAF_TEST_F5_REPOSITORY
try {
    $env:PSST_NO_AUTOINSTALL = '1'
    $env:PSST_NETCTX = 'OFF'
    $env:SWAGWAF_TEST_F5_REPOSITORY = $F5Repository
    # 0.6.x keeps the PassThru result contract this runner reads; 0.7+ needs review.
    Import-Module psst -MinimumVersion 0.6.2 -MaximumVersion 0.6.9999 -ErrorAction Stop
    "psst $((Get-Module psst).Version)" | Write-Host
    $run = psst -RootPath (Join-Path $PSScriptRoot 'tests') -Output Minimal -PassThru
    @{ total = $run.TotalCount; passed = $run.PassedCount; failed = $run.FailedCount
        skipped = $run.SkippedCount; result = [string]$run.Result; scope = 'Offline package and plan tests' } |
        ConvertTo-Json | Set-Content -LiteralPath $ResultPath -ErrorAction Stop
    if ($run.TotalCount -eq 0 -or $run.FailedCount -ne 0 -or [string]$run.Result -ne 'Passed') {
        throw "Offline PSST run failed; inspect $ResultPath"
    }
} finally {
    $env:PSST_NO_AUTOINSTALL = $oldInstall
    $env:PSST_NETCTX = $oldContext
    $env:SWAGWAF_TEST_F5_REPOSITORY = $oldRepository
}
