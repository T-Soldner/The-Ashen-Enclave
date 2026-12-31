# Offline integration tests. Only Preview and Prepare run, in a disposable repo.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$repo = Split-Path $PSScriptRoot -Parent
$scratch = Join-Path $repo '.codex_tmp'
$fixture = Join-Path $scratch ("review-test-" + [guid]::NewGuid())
$entry = Join-Path $fixture 'Workshop-Release.ps1'
function Check($condition, $message) {
    if (!$condition) { throw $message }
}
function Reject([scriptblock]$operation, $expected) {
    try { & $operation | Out-Null } catch {
        if ($_.Exception.Message -notlike "*$expected*") { throw }
        return
    }
    throw "Expected rejection: $expected"
}
function FixtureFile($name, $value = 'fixture') {
    $file = Join-Path $fixture $name
    [void][IO.Directory]::CreateDirectory((Split-Path $file -Parent))
    [IO.File]::WriteAllText($file, $value)
}
function LocalGit {
    & git -C $fixture @args
    if ($LASTEXITCODE) { throw "Fixture git failed: $args" }
}
function DummyPair($name,$dest) {
    foreach ($suffix in '.pbo','.pbo.AshenEnclave.bisign') {
        [IO.File]::WriteAllText((Join-Path $dest "$name$suffix"), 'test')
    }
}
function IgnoreGameProcess {}
function Preview($proposal, $expected, $base = '1.3.6.18') {
    $output = (& $entry @roots -Action Preview @proposal 6>&1) -join [char]10
    Check ($output.Contains("Version review: $base -> $expected")) $output
    Check ($output -match "ReviewCode '(REVIEW-[^']+)'") $output
    $Matches[1]
}
function Prepare($proposal,$code) {
    & $entry @roots -Action Prepare @proposal -ReviewCode $code 6>$null
}

New-Item -ItemType Directory -Path $fixture | Out-Null
Push-Location $fixture
try {
    Copy-Item -LiteralPath (Join-Path $repo 'Workshop-Release.ps1') -Destination $entry
    $roots = @{ArmaRoot=$fixture; Tools=$fixture}
    # PowerShell aliases shadow the real builder and process guard in this test only.
    Set-Alias BuildAddon DummyPair -Scope Script
    Set-Alias GameClosed IgnoreGameProcess -Scope Script
    $mock = '@The Ashen Enclave'
    [void][IO.Directory]::CreateDirectory("$fixture\$mock\Addons")
    DummyPair '615th_Radios' "$fixture\$mock\Addons"
    DummyPair 'TAECompositions' "$fixture\$mock\Addons"
    FixtureFile 'DSSignFile\AshenEnclave.bikey'
    foreach ($file in 'Mod.cpp','Logo_ca.paa','LogoOver_ca.paa','LogoSmall_ca.paa','Picture_co.paa',
                      'Logo.paa','LogoOver.paa','LogoSmall.paa','Picture.paa') { FixtureFile "$mock\$file" }
    # Replay the actual release which previously slipped through as a Revision.
    $history = [IO.File]::ReadAllText((Join-Path $repo 'CHANGELOG.md')).Replace("`r`n","`n")
    $entry18 = [regex]::Match($history, '(?ms)^## 1\.3\.6\.18 - .*?(?=^## )').Value
    $notes18 = @($entry18 -split '\n' | Where-Object { $_ -like '- *' } | ForEach-Object { $_.Substring(2) })
    $baseline = "# Changelog`n`n## 1.3.6.17 - December 28, 2026`n`n- Published release.`n"
    FixtureFile CHANGELOG.md $baseline
    FixtureFile TAECore/version.hpp
    LocalGit init -q -b dev
    LocalGit config user.name Fixture
    LocalGit config user.email fixture@example.invalid
    LocalGit config core.autocrlf false
    LocalGit add -- CHANGELOG.md TAECore/version.hpp
    LocalGit commit --quiet --no-gpg-sign -m 'Published baseline'
    LocalGit update-ref refs/remotes/origin/main HEAD
    FixtureFile TAEVehicles/config.cpp 'original'
    LocalGit add -- TAEVehicles/config.cpp
    $replay = @{Notes=$notes18; Categories=@('Capability','Capability','Fix','ClanSet','ClanSet','IndividualGear','IndividualGear')}
    $null = Preview $replay '1.3.7.0 (Content)' '1.3.6.17'
    $baseline = $baseline.Replace('## 1.3.6.17', $entry18 + '## 1.3.6.17')
    FixtureFile CHANGELOG.md $baseline
    LocalGit add -- CHANGELOG.md
    LocalGit commit --quiet --no-gpg-sign -m 'Published 1.3.6.18'
    LocalGit update-ref refs/remotes/origin/main HEAD
    FixtureFile '.codex_tmp/workshop/attempt-1.3.6.18.txt'
    $fix = @{Notes=@('Fixed a light.'); Categories=@('Fix')}
    Reject { Preview $fix '' } 'Bot-only'
    FixtureFile TAEVehicles/config.cpp
    LocalGit add -- TAEVehicles/config.cpp
    $first = Preview $fix '1.3.6.19 (Revision)'
    Reject { Prepare $fix $first } 'Confirm the reviewed level'
    $fix.Bump = 'Revision'
    $mixed = @{Notes=@('Fixed a light.', 'Added water launch.'); Categories=@('Fix','Capability')}
    $null = Preview $mixed '1.3.7.0 (Content)'
    $null = Preview @{Notes='New flight framework.'; Categories='NewFramework'} '1.4.0.0 (Feature)'
    $null = Preview @{Notes='Rebuilt the mod.'; Categories='Overhaul'} '2.0.0.0 (Major)'
    Reject { Preview @{Notes=$mixed.Notes; Categories='Fix'} '' } 'one -Categories'
    Reject { Preview @{Notes='Change.'; Categories='Typo'} '' } 'Unknown category'
    Reject { Preview @{Notes='New kit.'; Categories='ClanSet'; Bump='Revision'} '' } 'requires -Bump Content'
    Reject { Prepare $fix '' } 'Missing or stale'
    Reject { Prepare @{Notes='Different text.'; Categories='Fix'} $first } 'Missing or stale'
    Reject { Prepare @{Notes=$fix.Notes; Categories='Balance'} $first } 'Missing or stale'
    FixtureFile TAEVehicles/config.cpp 'different'
    LocalGit add -- TAEVehicles/config.cpp
    Reject { Prepare $fix $first } 'Missing or stale'
    Check ((Get-Content CHANGELOG.md -Raw) -ceq $baseline) 'A rejected review wrote the changelog.'
    Check (!(Test-Path '.codex_tmp/workshop/prepared.json')) 'A rejected review created a package.'
    Prepare $fix (Preview $fix '1.3.6.19 (Revision)')
    $pending = @{Categories=@('Fix')}
    $receiptPath = '.codex_tmp/workshop/prepared.json'
    $prepared = Get-Content $receiptPath -Raw | ConvertFrom-Json
    Check ((Preview $pending '1.3.6.19 (Revision)') -eq $prepared.reviewCode) 'Generated files invalidated the review.'
    LocalGit commit --quiet --no-gpg-sign -m 'Pending Git release'
    LocalGit update-ref refs/remotes/origin/main HEAD
    Reject { Preview $fix '' } 'pending entry'
    $expanded = (Get-Content CHANGELOG.md -Raw).Replace('- Fixed a light.', "- Fixed a light.`n- Added a clan kit.")
    FixtureFile CHANGELOG.md $expanded
    LocalGit add -- CHANGELOG.md
    $amend = @{Categories=@('Fix','ClanSet')}
    Reject { Prepare $amend $prepared.reviewCode } 'Missing or stale'
    $approved = Preview $amend '1.3.7.0 (Content)'
    Prepare $amend $approved
    Check ((Preview $amend '1.3.7.0 (Content)') -eq $approved) 'Repeat preparation changed the baseline.'
    $log = Get-Content CHANGELOG.md -Raw
    Check ($log.Contains('## 1.3.7.0 - ') -and !$log.Contains('## 1.3.6.19') -and $log.Contains('## 1.3.6.18 - ')) 'Incorrect pending heading.'
    Check ((Get-Content TAECore/version.hpp -Raw).Contains('TAE_VERSION_AR 1,3,7,0')) 'Header not promoted.'
    $prepared = Get-Content $receiptPath -Raw | ConvertFrom-Json
    Check ((Get-Content "$($prepared.dir)/notes.txt" -Raw) -ceq "The Ashen Enclave AUX | v1.3.7.0`n`n- Fixed a light.`n- Added a clan kit.") 'Review leaked into Workshop notes.'
    LocalGit commit --quiet --no-gpg-sign -m 'Promoted Git release'
    LocalGit update-ref refs/remotes/origin/main HEAD
    FixtureFile '.codex_tmp/workshop/attempt-1.3.7.0.txt'
    Reject { Prepare $amend $approved } 'unsubmitted entry'
    Write-Host 'PASS: classification, approval binding, pending promotion, published history and serialized notes.'
} finally {
    Pop-Location
    $dir = Get-Item -LiteralPath $fixture -Force
    if ($dir.Parent.FullName -ne (Resolve-Path -LiteralPath $scratch).Path -or
        $dir.Name -notlike 'review-test-*' -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Refusing to remove an unexpected test directory.'
    }
    Remove-Item -LiteralPath $dir.FullName -Recurse -Force
}
