#requires -Version 7.4
# --------------------------------------------------------------------------
# SCRIPT: Build-SwagWafStandalone.ps1
# ABSTRACT: Build a reproducible local standalone CLI dependency bundle.
# PURPOSE: Package the exact committed A2M8-F5 object core for standalone use.
# USAGE: pwsh -File .\deploy\Build-SwagWafStandalone.ps1 -F5Repository <repo> -OutputDirectory <new-dir>
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# ARCHITECT: JN
# TECHLEAD: JN
# VERSION: 0.1.0
# --------------------------------------------------------------------------
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$F5Repository,
    [Parameter(Mandatory)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
$commit = '08b11567ffdef3c12cfc80f6bb447bda72038656'
$hash = '0f1512d5b4ff667f20b1c648170a75a59ab91d0c4854c1396fb29fc61d5f28a7'
$output = [IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $output) { throw 'Output directory already exists; refusing to overwrite.' }
$info = [Diagnostics.ProcessStartInfo]::new('git')
$info.UseShellExecute = $false
$info.RedirectStandardOutput = $true
$info.RedirectStandardError = $true
foreach ($arg in @('-C', $F5Repository, 'cat-file', 'blob', "${commit}:pwsh/Functions-F5Object-Libs-v0.4.ps1")) {
    $info.ArgumentList.Add($arg)
}
$process = [Diagnostics.Process]::Start($info)
$bytes = [IO.MemoryStream]::new()
try {
    $errorRead = $process.StandardError.ReadToEndAsync()
    $process.StandardOutput.BaseStream.CopyTo($bytes)
    $process.WaitForExit()
    $null = $errorRead.GetAwaiter().GetResult()
    if ($process.ExitCode -ne 0) { throw 'Pinned library commit is unavailable; fetch or supply its repository before packaging.' }
    $actual = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes.ToArray())).ToLowerInvariant()
    if ($actual -cne $hash) { throw 'Pinned library blob SHA-256 mismatch.' }
    $null = New-Item -ItemType Directory -Path $output -ErrorAction Stop
    [IO.File]::WriteAllBytes((Join-Path $output 'Functions-F5Object-Libs-v0.4.ps1'), $bytes.ToArray())
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Invoke-SwagWafDeployment.ps1') -Destination $output
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'README.md') -Destination $output
    @{ f5Commit = $commit; f5BlobSha256 = $actual; psVersion = '7.4+'
        sshModule = 'Posh-SSH 3.1.1'; liveAcceptance = $false } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $output 'manifest.json')
    "PASS standalone package built at $output; library SHA-256 $actual"
} finally { $bytes.Dispose(); $process.Dispose() }
