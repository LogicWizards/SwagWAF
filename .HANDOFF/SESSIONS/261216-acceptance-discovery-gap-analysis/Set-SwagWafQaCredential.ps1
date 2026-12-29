# Stores the F5 QA admin credential in Windows Credential Manager via A2M8-Core (never echoed).
# Run with Windows PowerShell 5.1 so Get-Credential shows a GUI dialog.
param(
    [string]$Target = 'A2M8/vault/F5QA_ADMIN',
    [string]$UserName = 'admin',
    [string]$ResultPath = "$PSScriptRoot\Set-SwagWafQaCredential.result.json"
)
$ErrorActionPreference = 'Stop'
. 'D:\PROJECTS\wwwizards\A2M8-Core\WindowsCredentialManager.ps1'
$result = [ordered]@{ target = $Target; stored = $false; error = $null; at = (Get-Date).ToString('s') }
try {
    $cred = Get-Credential -UserName $UserName -Message "F5QA (F5QA-RH01/RH03) admin password -> $Target"
    if (-not $cred) { throw 'Cancelled.' }
    [A2M8.WindowsCredentialManager]::Write($Target, $cred.UserName, $cred.GetNetworkCredential().Password)
    $result.stored = [A2M8.WindowsCredentialManager]::Exists($Target)
    $result.user = $cred.UserName
} catch { $result.error = $_.Exception.Message }
$result | ConvertTo-Json | Set-Content $ResultPath
