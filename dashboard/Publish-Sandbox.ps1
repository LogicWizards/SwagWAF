# --------------------------------------------------------------------------
# SCRIPT: Publish-Sandbox.ps1
# --------------------------------------------------------------------------
# ABSTRACT: Publish only the existing two SwagWAF IIS-DEV mockup files.
# CREATED: 261228 BY: Joe Negron - LogicWizards
# UPDATED: 261228 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION: 0.1.0
# ARCHITECT: JN
# TECHLEAD: JN
# --------------------------------------------------------------------------
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$destination = 'C:\inetpub\BigIPReport\ReportsDEV\swagwaf-console-mockup'
if (-not (Test-Path -LiteralPath $destination -PathType Container)) {
    throw "Existing IIS-DEV mockup directory is missing: $destination"
}
foreach ($file in @('index.html', 'app.js')) {
    $source = Join-Path $PSScriptRoot $file
    $target = Join-Path $destination $file
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Sandbox source is missing: $source"
    }
    if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
        throw "Expected sandbox file is missing: $target"
    }
}
foreach ($file in @('index.html', 'app.js')) {
    $source = Join-Path $PSScriptRoot $file
    $target = Join-Path $destination $file
    Copy-Item -LiteralPath $source -Destination $target
    $sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
    $targetHash = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
    if ($sourceHash -ne $targetHash) {
        throw "Sandbox publish hash mismatch: $file"
    }
    [pscustomobject]@{ File = $file; SHA256 = $targetHash; Status = 'Verified' }
}
