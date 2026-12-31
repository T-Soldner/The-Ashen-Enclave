[CmdletBinding()]
param(
    [ValidateSet('Preview','Prepare','Release','Publish','BuildLocal')]
    [string]$Action = 'Preview',
    [string[]]$Notes,
    [ValidateSet('Major','Feature','Content','Revision')]
    [string]$Bump,
    [string[]]$Categories,
    [string]$ReviewCode,
    [string]$Approval,
    [string]$ArmaRoot = 'C:\Program Files (x86)\Steam\steamapps\common\Arma 3',
    [string]$Tools = 'D:\SteamLibrary\steamapps\common\Arma 3 Tools',
    [string[]]$LocalAddons
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Set-Location $PSScriptRoot
$item = '3690951630'
$mod = Join-Path $ArmaRoot '@The Ashen Enclave'
$work = Join-Path $PSScriptRoot '.codex_tmp\workshop'
$receipt = Join-Path $work 'prepared.json'
$buildRecords = Join-Path $work 'builds'
$versionHeader = Join-Path $PSScriptRoot 'TAECore\version.hpp'
$include = Join-Path $PSScriptRoot 'TAE_build_include.lst'
$addons = 'TAECore','TAEInsignias','TAEMarkers','TAEWeapons','TAEGear','TAEHUD','TAEDrones',
          'adv_aceCPR','TAEASTRS','TAEJLTSCompat','TAEUnits','TAEObjects','TAEVehicles'
$paths = $addons + @('Mod Stuff','TAE_build_include.lst','CHANGELOG.md')
$utf8 = New-Object System.Text.UTF8Encoding($false)
$nl = [char]10

function GitRun {
    $result = & git @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed: $args" }
    $result
}
function HashText([string]$text) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { [BitConverter]::ToString($sha.ComputeHash($utf8.GetBytes($text))).Replace('-','') }
    finally { $sha.Dispose() }
}
function SourceId([switch]$ContentOnly) {
    if (GitRun status --porcelain --untracked-files=all -- $paths | Where-Object { $_ -notmatch '^[AMD] ' }) {
        throw 'Stage the intended mod changes first. Unstaged or untracked release files found.'
    }
    # The review covers the notes separately and must survive generating the header.
    $scope = $paths
    if ($ContentOnly) { $scope += @(':(exclude)CHANGELOG.md', ':(exclude)TAECore/version.hpp') }
    HashText ((GitRun ls-files -s -- $scope) -join "|")
}
function PackageId([string]$folder) {
    $lines = foreach ($file in Get-ChildItem -LiteralPath $folder -Recurse -Force | Sort-Object FullName) {
        if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected link in package.' }
        if (!$file.PSIsContainer) { $file.FullName.Substring($folder.Length) + ':' + (Get-FileHash -LiteralPath $file.FullName).Hash }
    }
    HashText ($lines -join '|')
}
function GameClosed {
    if (Get-Process arma3,arma3_x64,arma3server,arma3server_x64 -ErrorAction SilentlyContinue) { throw 'Close Arma 3 before rebuilding.' }
}
function AddonInputId($name) {
    $tree = PackageId (Join-Path $PSScriptRoot $name)
    $rules = (Get-FileHash -LiteralPath $include).Hash
    $key = (Get-FileHash -LiteralPath "$Tools\DSSignFile\AshenEnclave.bikey").Hash
    HashText "v1|$name|$tree|$rules|$key"
}
function PairMatches($name,$folder) {
    $record = Join-Path $buildRecords "$name.json"
    $file = Join-Path $folder "$name.pbo"
    if (!(Test-Path -LiteralPath $record -PathType Leaf)) { return $false }
    try {
        $pair = Get-Content -LiteralPath $record -Raw | ConvertFrom-Json
        return ($pair.input -eq (AddonInputId $name) -and
            $pair.pbo -eq (Get-FileHash -LiteralPath $file).Hash -and
            $pair.signature -eq (Get-FileHash -LiteralPath "$file.AshenEnclave.bisign").Hash)
    } catch {
        Write-Warning "Cannot verify $name; a rebuild is required: $_"
        return $false
    }
}
function BuildAddon($name,$dest) {
    GameClosed
    $source = Join-Path $PSScriptRoot $name
    $inputId = AddonInputId $name
    $pbo = Join-Path $dest "$name.pbo"
    $output = & "$Tools\AddonBuilder\AddonBuilder.exe" $source $dest '-clear' "-include=$include" "-prefix=$name" "-toolsDirectory=$Tools"
    if ($LASTEXITCODE -or ($output -match '\[ERROR\]|Build failed') -or !(Test-Path $pbo)) {
        $output | Out-Host
        throw "Packing $name failed."
    }
    & "$Tools\DSSignFile\DSSignFile.exe" "$Tools\DSSignFile\AshenEnclave.biprivatekey" $pbo | Out-Host
    if ($LASTEXITCODE -or !(Test-Path "$pbo.AshenEnclave.bisign")) { throw "Signing $name failed." }
    if ($inputId -ne (AddonInputId $name)) { throw "Inputs changed while building $name." }
    $pair = @{input=$inputId; pbo=(Get-FileHash -LiteralPath $pbo).Hash;
              signature=(Get-FileHash -LiteralPath "$pbo.AshenEnclave.bisign").Hash}
    GameClosed
    foreach ($file in $pbo,"$pbo.AshenEnclave.bisign") {
        Copy-Item -LiteralPath $file -Destination "$mod\Addons" -Force
    }
    if ((Get-FileHash -LiteralPath "$mod\Addons\$name.pbo").Hash -ne $pair.pbo -or
        (Get-FileHash -LiteralPath "$mod\Addons\$name.pbo.AshenEnclave.bisign").Hash -ne $pair.signature) {
        throw "Installed files differ from the staged pair for $name."
    }
    New-Item -ItemType Directory -Path $buildRecords -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $buildRecords "$name.json"),($pair | ConvertTo-Json),$utf8)
    Write-Host "Verified installed PBO and signature: $name"
}
function CurrentVersion($text) {
    if ($text -notmatch '(?m)^## (\d+\.\d+\.\d+\.\d+) - ') { throw 'Missing serialized changelog heading.' }
    [version]$Matches[1]
}
function PreviousLog([string]$text) {
    ([regex]'(?ms)^## .*?(?=^## |\z)').Replace($text, '', 1).TrimEnd()
}
function VersionHeader([version]$number) {
    @(
        '// Major.Feature.Content.Revision. Generated from CHANGELOG.md by Workshop-Release.ps1.'
        "#define TAE_VERSION $($number.Major).$($number.Minor)"
        ('#define TAE_VERSION_STR "' + $number + '"')
        ('#define TAE_VERSION_AR ' + ("$number" -replace '\.',','))
        ''
    ) -join $nl
}
function ReviewVersion([version]$base, [string[]]$changes, [string[]]$kinds) {
    # Classify the effect of each change, not words like "added" in the notes.
    $levels = [ordered]@{
        Major    = @('Overhaul')
        Feature  = @('NewSystem','NewFramework')
        Content  = @('ClanSet','Faction','Vehicle','Weapon','Specialization','Capability','Migration','ContentPack')
        Revision = @('Fix','Balance','IndividualGear')
    }
    if (!$kinds -or $kinds.Count -ne $changes.Count) {
        throw "Supply one -Categories value per bullet ($($changes.Count) required). See WORKSHOP.md."
    }
    $impact = for ($i = 0; $i -lt $changes.Count; $i++) {
        $kind = $kinds[$i]
        $level = $levels.Keys | Where-Object { $kind -in $levels[$_] } | Select-Object -First 1
        if (!$level) {
            $allowed = foreach ($group in $levels.Values) { $group }
            throw "Unknown category '$kind'. Choose from: $($allowed -join ', ')."
        }
        Write-Host "  [$level / $kind] $($changes[$i])"
        $level
    }
    $deciding = $levels.Keys | Where-Object { $_ -in $impact } | Select-Object -First 1
    $reason = ($kinds | Where-Object { $_ -in $levels[$deciding] } | Select-Object -Unique) -join ', '
    $number = switch ($deciding) {
        'Major'    { [version]::new(($base.Major+1),0,0,0) }
        'Feature'  { [version]::new($base.Major,($base.Minor+1),0,0) }
        'Content'  { [version]::new($base.Major,$base.Minor,($base.Build+1),0) }
        'Revision' { [version]::new($base.Major,$base.Minor,$base.Build,($base.Revision+1)) }
    }
    Write-Host "Version review: $base -> $number ($deciding). Highest impact: $reason."
    $content = SourceId -ContentOnly
    $id = HashText ("$item|$base|$number|$deciding|$content|$($kinds -join ',')|$($changes -join $nl)")
    @{level=$deciding; version=$number; code="REVIEW-$number-$($id.Substring(0,16))"; categories=$kinds; content=$content}
}

$logPath = Join-Path $PSScriptRoot 'CHANGELOG.md'
$log = [IO.File]::ReadAllText($logPath)
$version = CurrentVersion $log
if ($Action -eq 'BuildLocal') {
    if (!$LocalAddons -or $Notes -or $Bump -or $Categories -or $ReviewCode -or $Approval -or @($LocalAddons | Where-Object { $_ -cnotin $addons }).Count) {
        throw 'BuildLocal requires only -LocalAddons with exact public addon names.'
    }
    GameClosed
    $dest = New-Item -ItemType Directory -Path (Join-Path $work ("local-" + [guid]::NewGuid()))
    Write-Host "Local build staging: $($dest.FullName)"
    foreach ($name in ($LocalAddons | Select-Object -Unique)) { BuildAddon $name $dest.FullName }
    return
}
if ($LocalAddons) { throw '-LocalAddons is only for BuildLocal.' }
if ($ReviewCode -and $Action -ne 'Prepare') { throw 'Use -ReviewCode only with Prepare.' }
if ($Approval -and $Action -ne 'Publish') { throw 'Use -Approval only with Publish.' }
if ($Bump -and !$Notes) { throw 'Use -Bump only with new -Notes.' }
if (($Notes -or $Categories) -and $Action -notin 'Preview','Prepare') {
    throw 'Review changes with Preview and Prepare, not Release or Publish.'
}
$branch = GitRun branch --show-current
$reviewing = $Action -eq 'Prepare' -or $Notes -or $Categories
$originalVersion = $version
$pendingMain = ''
if ($reviewing) {
    if ($branch -ne 'dev') { throw 'Review and prepare on dev.' }
    $mainLog = ((GitRun show origin/main:CHANGELOG.md) -join $nl).TrimEnd()
    $mainVersion = CurrentVersion $mainLog
    $published = $mainLog
    # A Git release can still be pending Workshop review. Only amend the exact
    # prepared tree, including repeat preparations before the next Git push.
    if (!(Test-Path -LiteralPath (Join-Path $work "attempt-$mainVersion.txt")) -and
        (Test-Path -LiteralPath $receipt -PathType Leaf)) {
        $previous = Get-Content -Raw -LiteralPath $receipt | ConvertFrom-Json
        $mainSource = HashText ((GitRun ls-tree -r '--format=%(objectmode) %(objectname) 0%x09%(path)' origin/main -- $paths) -join '|')
        if (($previous.version -eq "$mainVersion" -and $previous.source -eq $mainSource) -or
            ($previous.PSObject.Properties['pendingMain'] -and $previous.pendingMain -eq $mainSource)) {
            $pendingMain = $mainSource
            $published = PreviousLog $mainLog
        } elseif ($previous.version -eq "$mainVersion") {
            throw 'The local preparation receipt does not match the Git release on origin/main.'
        }
    }
    $normalized = $log.Replace("`r`n", $nl).TrimEnd()
    if ($Notes) {
        if ($pendingMain -or $normalized -cne $published) {
            throw 'Edit and stage the pending entry instead of starting another release. Do not change published history.'
        }
        $changes = @(foreach ($note in $Notes) {
            if (!$note.Trim() -or $note -match '[\r\n]') { throw 'Provide one non-empty line per change.' }
            $note.Trim()
        })
    } else {
        if ((PreviousLog $normalized) -cne $published -or $version -le (CurrentVersion $published)) {
            throw 'No single unsubmitted entry above published history. Use -Notes to start a new release.'
        }
        if (Test-Path -LiteralPath (Join-Path $work "attempt-$version.txt")) {
            throw 'Cannot amend a version after a Workshop upload attempt.'
        }
    }
    if (!$pendingMain -and !(GitRun diff --cached --name-only origin/main '--' $paths ':(exclude)CHANGELOG.md' ':(exclude)TAECore/version.hpp')) {
        throw 'No staged or committed public mod changes since origin/main. Bot-only changes do not advance the version.'
    }
}
if (!$Notes) {
    $body = (($log -split '(?m)^## ')[1] -split '\r?\n',2)[1].Trim() -replace '\r?\n +',' '
    $changes = @($body -split '\r?\n' | ForEach-Object {
        if ($_ -notmatch '^- \S') { throw 'Provide one player-facing bullet per change in CHANGELOG.md.' }
        $_.Substring(2)
    })
}
if ($reviewing) {
    $review = ReviewVersion (CurrentVersion $published) $changes $Categories
    $version = $review.version
    if ($Bump -and $Bump -ne $review.level) { throw "Classification requires -Bump $($review.level), not $Bump." }
    if ($version -lt $mainVersion) { throw 'Cannot downgrade the pending Git release.' }
    if (Test-Path -LiteralPath (Join-Path $work "attempt-$version.txt")) {
        throw 'The proposed version already has a Workshop upload attempt.'
    }
    if ($Action -eq 'Preview') {
        Write-Host "After classification approval, use -ReviewCode '$($review.code)' with Prepare."
    } elseif ($ReviewCode -cne $review.code) {
        throw 'Missing or stale version review. Run Preview and have the user confirm the proposed version before Prepare.'
    } elseif ($Notes -and !$Bump) {
        throw "Confirm the reviewed level with -Bump $($review.level) for new notes."
    }
    if ($Notes) {
        $date = (Get-Date).ToString('MMMM d, yyyy',[Globalization.CultureInfo]::InvariantCulture)
        $body = '- ' + ($changes -join "$nl- ")
        $log = $log.Insert($log.IndexOf('## '),"## $version - $date$nl$nl$body$nl$nl")
    } elseif ($version -ne $originalVersion) {
        $log = ([regex]'(?m)^## [\d.]+ - ').Replace($log, "## $version - ", 1)
    }
}
$header = VersionHeader $version
$currentHeader = [IO.File]::ReadAllText($versionHeader).Replace("`r`n",$nl)
$syncHeader = $currentHeader -cne $header
$text = "The Ashen Enclave AUX | v$version$nl$nl$body"
Write-Host $text
Write-Host "Workshop item: $item"

if ($Action -in 'Preview','Prepare') {
    $stale = foreach ($name in $addons) {
        if (($name -eq 'TAECore' -and $syncHeader) -or !(PairMatches $name "$mod\Addons")) { $name }
    }
    Write-Host "Rebuild list: $($stale -join ', ')"
    if ($Action -eq 'Preview') { return }
    if ($stale) { GameClosed }
    if ((SourceId -ContentOnly) -ne $review.content) { throw 'Mod changes since review. Preview again.' }
    if ($syncHeader) {
        if ((GitRun status --porcelain -- TAECore/version.hpp) -and $currentHeader -cne (VersionHeader $originalVersion)) {
            throw 'Review local version.hpp changes first.'
        }
        [IO.File]::WriteAllText($versionHeader,$header,$utf8)
        GitRun add -- TAECore/version.hpp
    }
    if ($Notes -or $version -ne $originalVersion) {
        [IO.File]::WriteAllText($logPath,$log,$utf8)
        GitRun add -- CHANGELOG.md
    }
    $sourceId = SourceId
    $dir = Join-Path $work ([guid]::NewGuid().ToString())
    $package = Join-Path $dir 'The Ashen Enclave'
    $dest = New-Item -ItemType Directory -Path "$package\Addons" -Force
    New-Item -ItemType Directory -Path "$package\Keys" | Out-Null
    # Only public assets, including the two existing binary-only addons.
    foreach ($name in ($addons + @('615th_Radios','TAECompositions'))) {
        if ($name -in $stale) { BuildAddon $name $dest.FullName }
        else {
            foreach ($suffix in '.pbo','.pbo.AshenEnclave.bisign') {
                $file = Get-Item -LiteralPath "$mod\Addons\$name$suffix"
                if (!$file.Length) { throw "Empty file: $file" }
                Copy-Item -LiteralPath $file.FullName -Destination $dest.FullName
            }
            if ($name -in $addons -and !(PairMatches $name $dest.FullName)) {
                throw "Source or installed pair changed while staging $name."
            }
        }
    }
    Copy-Item "$Tools\DSSignFile\AshenEnclave.bikey" "$package\Keys"
    foreach ($file in 'Mod.cpp','Logo_ca.paa','LogoOver_ca.paa','LogoSmall_ca.paa','Picture_co.paa',
                      'Logo.paa','LogoOver.paa','LogoSmall.paa','Picture.paa') {
        $from = if (Test-Path "Mod Stuff\$file") { "Mod Stuff\$file" } else { "$mod\$file" }
        Copy-Item -LiteralPath $from -Destination $package
    }
    if ((SourceId) -ne $sourceId) { throw 'Source changed during build.' }
    [IO.File]::WriteAllText("$dir\notes.txt",$text,$utf8)
    $state = @{dir=$dir; source=$sourceId; package=(PackageId $package); notes=(HashText $text); version="$version"
               pendingMain=$pendingMain; categories=$review.categories; reviewCode=$review.code}
    [IO.File]::WriteAllText($receipt,($state | ConvertTo-Json),$utf8)
    Write-Host "Prepared locally: $dir. No Git push or Workshop upload."
    return
}

if ($syncHeader) { throw 'TAECore version does not match the changelog. Prepare again.' }
$state = Get-Content -Raw -LiteralPath $receipt | ConvertFrom-Json
if (!$state.PSObject.Properties['reviewCode'] -or !$state.PSObject.Properties['categories']) {
    throw 'Preparation has no version review. Preview and prepare the complete update again.'
}
$review = ReviewVersion (CurrentVersion (PreviousLog $log)) $changes $state.categories
if ($review.version -ne $version -or $review.code -cne $state.reviewCode) {
    throw 'Version classification no longer matches. Review and prepare again.'
}
$package = Join-Path $state.dir 'The Ashen Enclave'
$noteFile = Join-Path $state.dir 'notes.txt'
if ($state.source -ne (SourceId) -or $state.version -ne "$version" -or $state.package -ne (PackageId $package) -or
    $state.notes -ne (HashText $text) -or $state.notes -ne (Get-FileHash $noteFile).Hash) {
    throw 'Prepared files or source changed. Prepare and review again.'
}
if ($branch -ne 'dev') { throw 'Run from dev.' }
$token = "PUBLISH-$item-$version-" + (HashText "$($state.package):$($state.notes)").Substring(0,12)
if ($Action -eq 'Publish' -and $Approval -cne $token) { throw 'Explicit approval for this package is required.' }
GitRun fetch origin dev main
GitRun merge-base --is-ancestor origin/dev HEAD
GitRun merge-base --is-ancestor origin/main HEAD
if ($Action -eq 'Release') {
    $staged = @(GitRun diff --cached --name-only --no-renames)
    foreach ($file in $staged) {
        if (($file -split '/')[0] -notin $paths) { throw "Unrelated staged file: $file" }
    }
    if ($staged.Count) {
        GitRun diff --cached --check
        GitRun commit -m "Release ${version}: The Ashen Enclave AUX"
    }
    if ((SourceId) -ne $state.source) { throw 'Source changed after commit.' }
    GitRun merge-base --is-ancestor main HEAD
    GitRun push --atomic origin HEAD:refs/heads/dev HEAD:refs/heads/main
    GitRun update-ref refs/heads/main HEAD (GitRun rev-parse main)
    Write-Host "Git release ready. No Workshop upload. Review $noteFile and $package"
    Write-Host "Approval code: $token"
    return
}
if ((GitRun rev-parse HEAD) -ne (GitRun rev-parse origin/main) -or
    (GitRun rev-parse HEAD) -ne (GitRun rev-parse origin/dev) -or (GitRun diff --cached --name-only)) {
    throw 'Release the reviewed commit to both branches first.'
}
$publisher = "$Tools\Publisher\PublisherCmd.exe"
if (!(Test-Path $publisher)) { throw 'PublisherCmd not found.' }
# Consume approval before invoking Steam. Never retry an uncertain upload automatically.
$attempt = Join-Path $work "attempt-$version.txt"
New-Item -ItemType File -Path $attempt -Value $token | Out-Null
& $publisher update "/id:$item" "/path:$package" "/changeNoteFile:$noteFile"
if ($LASTEXITCODE -ne 0) { throw 'Check Workshop before any retry.' }
Write-Host "Publisher exited successfully. Verify Workshop item $item."
