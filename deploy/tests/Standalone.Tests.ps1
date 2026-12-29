# --------------------------------------------------------------------------
# SCRIPT: Standalone.Tests.ps1
# ABSTRACT: Offline package and SwagWAF CLI planning contract.
# PURPOSE: Verify packaging, planning and disabled live actions without devices.
# USAGE: Run through deploy\Test-SwagWafStandalone.ps1.
# CREATED: 261229 BY: Joe Negron - LogicWizards
# UPDATED: 261229 BY: Joe Negron - LogicWizards
# AGENT: JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# ARCHITECT: JN
# TECHLEAD: JN
# VERSION: 0.1.0
# --------------------------------------------------------------------------
BeforeAll {
    $script:root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
    $script:f5 = $env:SWAGWAF_TEST_F5_REPOSITORY
    if (-not $script:f5) { throw 'Set SWAGWAF_TEST_F5_REPOSITORY to a repository containing the pinned F5 commit.' }
    $script:package = Join-Path $TestDrive 'package'
    & (Join-Path $script:root 'deploy\Build-SwagWafStandalone.ps1') -F5Repository $script:f5 -OutputDirectory $script:package
    $script:cli = Join-Path $script:package 'Invoke-SwagWafDeployment.ps1'
    . (Join-Path $script:package 'Functions-F5Object-Libs-v0.4.ps1')
    $script:private = Join-Path $TestDrive 'private'
    $null = New-Item -ItemType Directory -Path $script:private
    $acl = [Security.AccessControl.DirectorySecurity]::new()
    $acl.SetAccessRuleProtection($true, $false)
    $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
    $acl.SetOwner($sid)
    foreach ($principal in @($sid.Value, 'S-1-5-18', 'S-1-5-32-544')) {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
            [Security.Principal.SecurityIdentifier]::new($principal), 'FullControl',
            'ContainerInherit, ObjectInherit', 'None', 'Allow'))
    }
    Set-Acl -LiteralPath $script:private -AclObject $acl
    $script:state = @{
        target = 'https://f5.example.test'; deviceId = 'synthetic-active'
        guard = @{ role = 'active'; mode = 'standalone'; syncState = 'standalone'; autoSync = $false
            consumersKnown = $true; otherRuleConsumers = @(); otherGroupConsumers = @() }
        vip = @{ name = '/Common/canary'; rules = @('/Common/old') }
        rule = @{ name = '/Common/candidate'; exists = $false; source = $null }
        dataGroup = @{ name = '/Common/canary_DG'; exists = $true; type = 'string'
            records = @(@{ name = 'retain'; data = 'unchanged' }) }
    }
    $script:statePath = Join-Path $script:private 'state.json'
    $script:state | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $script:statePath
    $script:commit = (& git -C $script:root rev-parse HEAD).Trim()
}

Describe 'Standalone package and candidate-bound plans' {
    It 'builds a pinned self-contained library bundle and rejects replacement' {
        (Get-FileHash (Join-Path $script:package 'Functions-F5Object-Libs-v0.4.ps1')).Hash.ToLowerInvariant() |
            Should -BeExactly '0f1512d5b4ff667f20b1c648170a75a59ab91d0c4854c1396fb29fc61d5f28a7'
        $manifest = Get-Content -LiteralPath (Join-Path $script:package 'manifest.json') -Raw | ConvertFrom-Json
        $manifest.f5Commit | Should -BeExactly '08b11567ffdef3c12cfc80f6bb447bda72038656'
        $manifest.f5BlobSha256 | Should -BeExactly '0f1512d5b4ff667f20b1c648170a75a59ab91d0c4854c1396fb29fc61d5f28a7'
        $manifest.liveAcceptance | Should -BeFalse
        { & (Join-Path $script:root 'deploy\Build-SwagWafStandalone.ps1') -F5Repository $script:f5 -OutputDirectory $script:package } |
            Should -Throw '*already exists*'
    }

    It 'plans from the committed candidate, preserving unrelated records and replacing exactly the approved slot' {
        $changes = Join-Path $script:private 'changes.json'
        '{"canary_build_header":"1"}' | Set-Content -LiteralPath $changes
        $path = Join-Path $script:private 'plan.json'
        $result = & $script:cli -Action Plan -StatePath $script:statePath -ChangesPath $changes -PlanPath $path `
            -Repository $script:root -Commit $script:commit -AttachIndex 0 -ReplaceRule '/Common/old' | ConvertFrom-Json
        $plan = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json -AsHashtable
        $result.planId | Should -BeExactly $plan.id
        $plan.after.vip.rules[0] | Should -BeExactly '/Common/candidate'
        ($plan.after.dataGroup.records | Where-Object name -eq 'retain').data | Should -BeExactly 'unchanged'
        ($plan.after.dataGroup.records | Where-Object name -eq 'canary_build_header').data | Should -BeExactly '1'
    }

    It 'rejects unsafe settings without creating a plan or using credentials' {
        $changes = Join-Path $script:private 'invalid.json'
        '{"max_requests":"0"}' | Set-Content -LiteralPath $changes
        $path = Join-Path $script:private 'invalid-plan.json'
        { & $script:cli -Action Plan -StatePath $script:statePath -ChangesPath $changes -PlanPath $path `
            -Repository $script:root -Commit $script:commit -AttachIndex 0 -ReplaceRule '/Common/old' } | Should -Throw '*positive integer*'
        Test-Path -LiteralPath $path | Should -BeFalse
    }

    It 'blocks insertion beside an existing attachment without explicit replacement' {
        $changes = Join-Path $script:private 'no-replacement.json'
        '{}' | Set-Content -LiteralPath $changes
        $path = Join-Path $script:private 'no-replacement-plan.json'
        { & $script:cli -Action Plan -StatePath $script:statePath -ChangesPath $changes -PlanPath $path `
            -Repository $script:root -Commit $script:commit -AttachIndex 1 } | Should -Throw '*explicit replacement*'
        Test-Path -LiteralPath $path | Should -BeFalse
    }

    It 'rejects a tampered dependency before any action' {
        $other = Join-Path $TestDrive 'wrong.ps1'
        'not the pinned library' | Set-Content -LiteralPath $other
        { & $script:cli -Action Plan -LibraryPath $other } | Should -Throw '*SHA-256*'
    }

    It 'blocks live actions before credential acquisition unless explicitly opted in' {
        { & $script:cli -Action Discover } | Should -Throw '*experimental*'
        { & $script:cli -Action Apply } | Should -Throw '*experimental*'
    }

    It 'keeps live writes disabled even with the experimental switch' {
        { & $script:cli -Action Apply -EnableExperimentalLiveTransport } | Should -Throw '*mutation is disabled*'
        { & $script:cli -Action Restore -EnableExperimentalLiveTransport } | Should -Throw '*mutation is disabled*'
    }
}
