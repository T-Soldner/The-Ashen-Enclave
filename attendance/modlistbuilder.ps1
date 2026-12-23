#requires -Version 5.1
<#
Central-cache edition: update preset items via SteamCMD and generate a parameter file
pointing directly at SteamCMD's numeric Workshop folders. No mod copying or cleanup.
Stop the server and disable automatic restarts before updating this shared cache.
Updating a shared mod affects every parameter file referencing it. No mod rollback.
Exit codes: 0 = complete; 2 = parameter file written with skipped mods; 1 = failed.
#>
[CmdletBinding()]
param(
    [string]$PresetPath,
    [string]$ModlistName,
    [string]$BaseModsPath,
    [string]$ParamOutputRoot,
    [string]$LogsPath = 'D:\ArmA3\A3Master\mods\LOGS',
    [string[]]$ExcludedMods = @('!DO_NOT_CHANGE_FILES_IN_THESE_FOLDERS'),
    [string]$SteamCmdPath = 'C:\SteamCMD\steamcmd.exe',
    [string]$SteamUsername,
    [string]$TaePython = 'python.exe',
    [string]$TaeExporter = 'D:\TAEAttendance\service\export_specializations.py',
    [string]$TaeDatabase = 'D:\TAEAttendance\data\attendance.sqlite3',
    [ValidateRange(1,1440)][int]$SteamTimeoutMinutes = 120,
    [switch]$UpdateWithSteamCMD,
    [switch]$UpdateArmaServer,
    [string]$ArmaServerPath = 'D:\ArmA3\A3Master',
    [switch]$NoPause,
    [switch]$AuditKeysOnly,
    [string]$SignatureChecker
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$exitCode = 1
$lock = $null
$cacheLock = $null
$errorLog = $null

function Update-SteamProgressData([hashtable]$State, [string]$Chunk, [string]$Stream, [switch]$Flush) {
    if ($Chunk.Length) { $State.LastOutput = [datetime]::UtcNow }
    $text = $State.Buffers[$Stream] + $Chunk
    $lines = [regex]::Split($text, '\r\n|\n|\r')
    $limit = $lines.Length - 1
    $State.Buffers[$Stream] = $lines[$limit]
    if ($Flush) { $limit = $lines.Length; $State.Buffers[$Stream] = '' }
    for ($i = 0; $i -lt $limit; $i++) {
        $line = $lines[$i]
        $id = $null
        $result = $null
        if ($line -match 'Success\. Downloaded item\s+([1-9][0-9]*)\b') {
            $id = $Matches[1]; $result = 'Validated'
        } elseif ($line -match '(?i)(?:ERROR|Failed).*?(?:download(?:ed)?\s+item|workshop item)\s+([1-9][0-9]*)\b') {
            $id = $Matches[1]; $result = 'Failed'
        } elseif ($line -match '(?i)(?:Downloading item\s+|^\s*workshop_download_item\s+107410\s+)([1-9][0-9]*)\b') {
            $id = $Matches[1]
        }
        if ($id -and $State.Names.ContainsKey($id)) {
            if ($result) {
                if (-not $State.Results.ContainsKey($id)) {
                    $State.Results[$id] = $result
                    Write-Host ("`n[{0}/{1}] {2}: {3} [{4}]" -f $State.Results.Count, $State.Names.Count, $result, $State.Names[$id], $id)
                }
                if ($State.Current -eq $id) { $State.Current = '' }
            } else { $State.Current = $id }
        }
    }
}

function Read-SteamActivityLog([hashtable]$Cursor) {
    $stream = $null
    try {
        if (-not [IO.File]::Exists($Cursor.Path)) { return '' }
        $stream = [IO.File]::Open($Cursor.Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)
        if ($stream.Length -lt $Cursor.Offset) { $Cursor.Offset = 0L }
        # Bound each poll; monitoring must not stall the updater on a large log.
        if ($stream.Length - $Cursor.Offset -gt 65536) { $Cursor.Offset = $stream.Length - 65536 }
        [void]$stream.Seek($Cursor.Offset, [IO.SeekOrigin]::Begin)
        $buffer = New-Object byte[] 65536
        $count = $stream.Read($buffer, 0, $buffer.Length)
        $Cursor.Offset = $stream.Position
        if ($count) { return [Text.Encoding]::UTF8.GetString($buffer, 0, $count) }
        return ''
    } catch { return '' } finally { if ($stream) { $stream.Dispose() } }
}

function Get-SteamIoSnapshot([Diagnostics.Process]$Process) {
    if (-not ('ArmaSteamMonitor.ProcessIO' -as [type])) {
        Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
namespace ArmaSteamMonitor {
    [StructLayout(LayoutKind.Sequential)]
    public struct Counters {
        public ulong ReadOps, WriteOps, OtherOps, ReadBytes, WriteBytes, OtherBytes;
    }
    public static class ProcessIO {
        [DllImport("kernel32.dll", SetLastError=true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool GetProcessIoCounters(IntPtr process, out Counters counters);
    }
}
'@
    }
    try {
        $counter = New-Object ArmaSteamMonitor.Counters
        if (-not [ArmaSteamMonitor.ProcessIO]::GetProcessIoCounters($Process.Handle, [ref]$counter)) { return $null }
        return @{ Read=[double]$counter.ReadBytes; Write=[double]$counter.WriteBytes; Cpu=$Process.TotalProcessorTime.TotalSeconds }
    } catch { return $null }
}


function Invoke-SteamDownload([string]$Exe, [string]$Job, [string]$Log, [int]$TimeoutMinutes, [object[]]$SelectedMods) {
    $info = [Diagnostics.ProcessStartInfo]::new()
    $info.FileName = $Exe
    $info.WorkingDirectory = Split-Path -Parent $Exe
    $info.Arguments = '+runscript "' + $Job + '"'
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $false
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.RedirectStandardInput = $false
    $process = [Diagnostics.Process]::new()
    $process.StartInfo = $info
    $writer = [IO.StreamWriter]::new($Log, $false, [Text.UTF8Encoding]::new($false))
    $writer.AutoFlush = $true
    $progressState = @{
        Names = @{}; Results = @{}; Current = ''
        Buffers = @{ stdout = ''; stderr = '' }; LastOutput = [datetime]::UtcNow
    }
    foreach ($mod in $SelectedMods) { $progressState.Names[$mod.Id] = $mod.DisplayName }
    $nativeCursors = @('workshop_log.txt','content_log.txt') | ForEach-Object {
        $nativePath = Join-Path $info.WorkingDirectory ('logs\' + $_)
        $offset = 0L
        if ([IO.File]::Exists($nativePath)) { $offset = ([IO.FileInfo]$nativePath).Length }
        @{ Path=$nativePath; Offset=$offset }
    }
    $activityPath = [IO.Path]::ChangeExtension($Log, 'activity.log')
    $activityWriter = [IO.StreamWriter]::new($activityPath, $false, [Text.UTF8Encoding]::new($false))
    $activityWriter.AutoFlush = $true
    $activitySummary = 'Waiting for first activity sample'
    $previousIo = $null
    $nextActivity = 0
    $nextProgress = 0
    $started = $false
    try {
        $started = $process.Start()
        if (-not $started) { throw 'Could not start SteamCMD.' }
        # Preserve the console and inherited input, as in the working direct CMD launch.
        $outDecoder = $process.StandardOutput.CurrentEncoding.GetDecoder()
        $errDecoder = $process.StandardError.CurrentEncoding.GetDecoder()
        $outChars = New-Object char[] 8192
        $errChars = New-Object char[] 8192
        $outBuffer = New-Object byte[] 4096
        $errBuffer = New-Object byte[] 4096
        $outTask = $process.StandardOutput.BaseStream.ReadAsync($outBuffer, 0, 4096)
        $errTask = $process.StandardError.BaseStream.ReadAsync($errBuffer, 0, 4096)
        $watch = [Diagnostics.Stopwatch]::StartNew()
        $nextStatus = 30
        while ($null -ne $outTask -or $null -ne $errTask -or -not $process.HasExited) {
            if ($null -ne $outTask -and $outTask.IsCompleted) {
                $count = $outTask.GetAwaiter().GetResult()
                if ($count -gt 0) {
                    $charCount = $outDecoder.GetChars($outBuffer, 0, $count, $outChars, 0, $false)
                    $chunk = [string]::new($outChars, 0, $charCount)
                    [Console]::Write($chunk)
                    $writer.Write($chunk)
                    Update-SteamProgressData $progressState $chunk 'stdout'
                    $outTask = $process.StandardOutput.BaseStream.ReadAsync($outBuffer, 0, 4096)
                } else { $outTask = $null }
            }
            if ($null -ne $errTask -and $errTask.IsCompleted) {
                $count = $errTask.GetAwaiter().GetResult()
                if ($count -gt 0) {
                    $charCount = $errDecoder.GetChars($errBuffer, 0, $count, $errChars, 0, $false)
                    $chunk = [string]::new($errChars, 0, $charCount)
                    [Console]::Write($chunk)
                    $writer.Write($chunk)
                    Update-SteamProgressData $progressState $chunk 'stderr'
                    $errTask = $process.StandardError.BaseStream.ReadAsync($errBuffer, 0, 4096)
                } else { $errTask = $null }
            }
            if ($watch.Elapsed.TotalSeconds -ge $nextActivity) {
                $snapshot = Get-SteamIoSnapshot $process
                $activitySummary = 'Process activity unavailable'
                if ($snapshot -and $previousIo) {
                    $readDelta = [math]::Max(0, $snapshot.Read - $previousIo.Read)
                    $writeDelta = [math]::Max(0, $snapshot.Write - $previousIo.Write)
                    $cpuDelta = [math]::Max(0, $snapshot.Cpu - $previousIo.Cpu)
                    $activitySummary = ('Since last sample: I/O read {0:N1} MiB, write {1:N1} MiB; CPU {2:N2}s (not network-only)' -f ($readDelta/1MB),($writeDelta/1MB),$cpuDelta)
                    if ($readDelta -eq 0 -and $writeDelta -eq 0 -and $cpuDelta -lt 0.01) {
                        $activitySummary = 'No measurable process activity this sample; not proof of a stall'
                    }
                }
                $previousIo = $snapshot
                foreach ($cursor in $nativeCursors) {
                    $nativeText = Read-SteamActivityLog $cursor
                    if ($nativeText.Length) {
                        $activityWriter.WriteLine("[$([datetime]::Now.ToString('HH:mm:ss'))] Native log: $($cursor.Path)")
                        $activityWriter.Write($nativeText)
                        $recentLines = @($nativeText -split '[\r\n]+' | Where-Object { $_.Trim().Length } | Select-Object -Last 3)
                        foreach ($line in $recentLines) { Write-Host "[Steam native log] $line" }
                        $activitySummary += ' | Steam native log changed'
                    }
                }
                $message = "[$([datetime]::Now.ToString('HH:mm:ss'))] $activitySummary"
                Write-Host "`n$message"
                $activityWriter.WriteLine($message)
                $nextActivity = $watch.Elapsed.TotalSeconds + 5
            }
            if ($watch.Elapsed.TotalSeconds -ge $nextProgress) {
                $total = $progressState.Names.Count
                $finished = $progressState.Results.Count
                $ok = @($progressState.Results.Values | Where-Object { $_ -eq 'Validated' }).Count
                $failed = $finished - $ok
                $percent = 0
                if ($total) { $percent = [int][math]::Floor(100 * $finished / $total) }
                $current = 'Waiting for SteamCMD to report the next mod'
                if ($progressState.Current) { $current = $progressState.Names[$progressState.Current] + ' [' + $progressState.Current + ']' }
                $quietSeconds = [int]([datetime]::UtcNow - $progressState.LastOutput).TotalSeconds
                $status = "$finished/$total finished | $ok validated | $failed failed | elapsed $($watch.Elapsed.ToString('hh\:mm\:ss')) | no output ${quietSeconds}s"
                Write-Progress -Id 1 -Activity 'SteamCMD: updating and validating mods (progress by mod count)' -Status $status -CurrentOperation ($current + ' | ' + $activitySummary) -PercentComplete $percent
                $nextProgress = $watch.Elapsed.TotalSeconds + 1
            }
            if ($watch.Elapsed.TotalMinutes -ge $TimeoutMinutes) {
                throw "SteamCMD exceeded $TimeoutMinutes minutes. Deployment cancelled; existing parameter file preserved; shared cache may have changed. Log: $Log"
            }
            if ($watch.Elapsed.TotalSeconds -ge $nextStatus) {
                Write-Host "`nSteamCMD still running ($([int]$watch.Elapsed.TotalSeconds)s). This is a heartbeat, not download progress. Log: $Log"
                $nextStatus += 30
            }
            Start-Sleep -Milliseconds 100
        }
        $process.WaitForExit()
        Update-SteamProgressData $progressState '' 'stdout' -Flush
        Update-SteamProgressData $progressState '' 'stderr' -Flush
        return $process.ExitCode
    } finally {
        try {
            if ($started -and -not $process.HasExited) {
                $process.Kill()
                $process.WaitForExit()
            }
        } finally {
            Write-Progress -Id 1 -Activity 'SteamCMD: updating and validating mods' -Completed
            $activityWriter.Dispose()
            $writer.Dispose()
            $process.Dispose()
        }
    }
}

function Read-MenuChoice([string]$Prompt, [int]$Maximum) {
    while ($true) {
        $answer = Read-Host "$Prompt (1-$Maximum, Q to cancel)"
        if ($null -eq $answer -or $answer -match '^\s*q\s*$') { throw 'Update cancelled.' }
        $number = 0
        if ([int]::TryParse($answer.Trim(), [ref]$number) -and $number -ge 1 -and $number -le $Maximum) {
            return $number
        }
        Write-Host 'Enter one of the listed numbers, or Q to cancel.'
    }
}

function Select-PresetFile([string]$Folder) {
    $files = @(Get-ChildItem -LiteralPath $Folder -File |
        Where-Object { $_.Extension -in @('.html', '.htm') } |
        Sort-Object @{ Expression = {
            $suggested = Get-SuggestedModlist $_.FullName
            if ($suggested -eq 'tae') { 0 }
            elseif ($suggested -eq 'StrykerPW') { 1 }
            else { 2 }
        } }, @{ Expression = {
            if ((Get-SuggestedModlist $_.FullName) -eq 'tae' -and
                $_.BaseName -match '(?<date>[0-9]{8})(?:\s+\([0-9]+\))?$') {
                -[int]$Matches['date']
            } else { 0 }
        } }, Name)
    Write-Host "`n=== Choose a preset ==="
    Write-Host "Preset folder: $Folder"
    for ($i = 0; $i -lt $files.Count; $i++) { Write-Host "  $($i + 1). $($files[$i].Name)" }
    $browseChoice = $files.Count + 1
    Write-Host "  $browseChoice. Enter a preset path elsewhere"
    $choice = Read-MenuChoice 'Preset number' $browseChoice
    if ($choice -eq $browseChoice) {
        return (Read-Host 'Full path to exported preset HTML').Trim().Trim('"')
    }
    return $files[$choice - 1].FullName
}

function Get-SuggestedModlist([string]$PresetFile) {
    # Match preset filenames case-insensitively; return names without .txt.
    # Allow Windows duplicate-download suffixes such as " (1)".
    $stem = [IO.Path]::GetFileNameWithoutExtension($PresetFile)
    if ($stem -match '\b501st\s+Journal\b') { return 'tae501' }
    if ($stem -match '\bProject\s+Wingman\b') { return 'StrykerPW' }
    if ($stem -match '^(?:Arma 3 Preset\s+)?TAE\s+(?<date>[0-9]{8})(?:\s+\([0-9]+\))?$') {
        $dateValue = [datetime]::MinValue
        if ([datetime]::TryParseExact($Matches['date'], 'yyyyMMdd',
                [Globalization.CultureInfo]::InvariantCulture,
                [Globalization.DateTimeStyles]::None, [ref]$dateValue)) {
            return 'tae'
        }
    }
    return $null
}

function Assert-NoReparseAncestor([string]$Path) {
    $cursor = [IO.Path]::GetFullPath($Path)
    while ($cursor) {
        if (Test-Path -LiteralPath $cursor) {
            $item = Get-Item -LiteralPath $cursor -Force
            if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Deployment paths must not pass through links/junctions: $cursor"
            }
        }
        $parent = [IO.Directory]::GetParent($cursor)
        if ($null -eq $parent) { break }
        $cursor = $parent.FullName
    }
}

function Get-ChildPath([string]$Root, [string]$Name) {
    $prefix = [IO.Path]::GetFullPath($Root).TrimEnd('\') + '\'
    $result = [IO.Path]::GetFullPath((Join-Path $Root $Name))
    if (-not $result.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Path escapes the configured root: $result"
    }
    return $result
}

function Assert-ServerStopped {
    $servers = @(Get-Process | Where-Object { $_.ProcessName -match '^arma3server(?:_.*)?$' })
    if ($servers.Count) { throw 'Stop all local Arma 3 dedicated server processes before updating.' }
}

function Get-ServerOnlyParameters([string]$Name, [string]$ServerRoot) {
    if ($Name -ne 'tae') { return }
    $attendance = 'D:\TAEAttendance\@TAEServer'
    foreach ($pbo in @(
        (Join-Path $attendance 'Addons\taeattendance.pbo')
        (Join-Path $attendance 'Addons\TAEPersonnel.pbo')
    )) {
        if (-not (Test-Path -LiteralPath $pbo -PathType Leaf)) {
            throw "Required TAE server-only PBO not found: $pbo. Existing parameter file preserved."
        }
    }
    '-serverMod="' + $attendance + '"'
    '-filePatching'
}

function Update-TaeAssignments([string]$ServerRoot) {
    foreach ($required in @($TaeExporter, $TaeDatabase)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) { throw "TAE assignment refresh requires: $required" }
    }
    $python = Get-Command $TaePython -CommandType Application -All -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notmatch '\\Microsoft\\WindowsApps\\' } |
        Select-Object -First 1 -ExpandProperty Source
    if (-not $python) { throw 'No usable Python executable found. Set TaePython to the full path to python.exe.' }
    $dir = Get-ChildPath $ServerRoot 'userconfig\TAE'
    & $python -B $TaeExporter --db $TaeDatabase --guild-id 1477486339984199932 --personnel-dir $dir | Out-Host
    if ($LASTEXITCODE -ne 0) { throw 'TAE personnel export failed.' }
    $snapshots = Get-ChildItem -LiteralPath $dir -File |
        Where-Object { $_.Name -match '^personnel(?:-\d+)?\.txt$' -and $_.Length -gt 0 }
    if (!$snapshots) { throw 'No TAE personnel snapshots found.' }
    Write-Host "TAE personnel export verified." -ForegroundColor Green
}

function Get-SignatureKeyHash($Signature) {
    # A BISIGN starts with the serialized BIKEY: NUL-terminated name, length, blob.
    if ($Signature.Length -gt 1MB) { return }
    $data = [IO.File]::ReadAllBytes($Signature.FullName)
    $offset = [Array]::IndexOf($data,[byte]0) + 1
    if ($offset -lt 2 -or $offset + 4 -gt $data.Length) { return }
    $size = [BitConverter]::ToUInt32($data,$offset)
    $end = $offset + 4 + $size
    if (!$size -or $end -ge $data.Length) { return }
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($data,0,$end)).Replace('-','') }
    finally { $sha.Dispose() }
}

function Invoke-KeyAudit($Selected, $KeyFolder, $Policy, $Report, $Checker, [bool]$Install) {
    Assert-NoReparseAncestor $KeyFolder
    if (!(Test-Path -LiteralPath $KeyFolder -PathType Container)) { throw "Missing server Keys directory: $KeyFolder" }
    $approved = @{}
    foreach ($row in (Import-Csv -LiteralPath $Policy)) {
        if ($row.WorkshopId -notmatch '^\d+$' -or $row.Key -notmatch '^[\w. -]+\.bikey$' -or
            $row.SHA256 -notmatch '^[A-F0-9]{64}$') { throw "Invalid key policy: $Policy" }
        $approved["$($row.WorkshopId)/$($row.Key)"] = $row.SHA256
    }
    if (!$approved.Count) { throw 'Empty key policy.' }
    $installed = @{}
    foreach ($key in Get-ChildItem -LiteralPath $KeyFolder -File -Filter '*.bikey') {
        Assert-NoReparseAncestor $key.FullName
        $installed[$key.Name] = (Get-FileHash -LiteralPath $key.FullName -Algorithm SHA256).Hash
    }
    $results = [Collections.Generic.List[object]]::new()
    function Record($mod, $file, $status, $detail) {
        $results.Add([pscustomobject]@{ WorkshopId=$mod.Id; Mod=$mod.Name; File=$file; Status=$status; Detail=$detail })
    }
    # Only copy the exact bytes that passed the ID, filename and fingerprint checks.
    foreach ($mod in $Selected) {
        $seen = @{}
        foreach ($key in Get-ChildItem -LiteralPath $mod.FullName -Recurse -File -Filter '*.bikey') {
            Assert-NoReparseAncestor $key.FullName
            $name = $key.Name
            $id = "$($mod.Id)/$name"
            $seen[$id] = $true
            $bytes = [IO.File]::ReadAllBytes($key.FullName)
            $sha = [Security.Cryptography.SHA256]::Create()
            try { $hash = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-','') }
            finally { $sha.Dispose() }
            if ($installed.ContainsKey($name) -and $installed[$name] -ne $hash) {
                Record $mod $name 'Conflict' $hash
            } elseif ($installed.ContainsValue($hash)) {
                Record $mod $name 'Already installed' $hash
            } elseif (!$approved.ContainsKey($id)) {
                Record $mod $name 'Unapproved' $hash
            } elseif ($approved[$id] -ne $hash) {
                Record $mod $name 'Changed' $hash
            } elseif (!$Install) {
                Record $mod $name 'Would install' $hash
            } else {
                $dest = Get-ChildPath $KeyFolder $name
                $temp = Get-ChildPath $KeyFolder ([guid]::NewGuid().ToString('N') + '.tmp')
                [IO.File]::WriteAllBytes($temp,$bytes)
                try { [IO.File]::Move($temp,$dest) }
                finally { if ([IO.File]::Exists($temp)) { [IO.File]::Delete($temp) } }
                $installed[$name] = $hash
                Record $mod $name 'Installed' $hash
            }
        }
        foreach ($id in $approved.Keys) {
            if ($id.StartsWith("$($mod.Id)/") -and !$seen[$id]) {
                Record $mod ($id.Split('/')[1]) 'Missing source key' $approved[$id]
            }
        }
    }
    # A matching public key does not prove validity; only the optional
    # Bohemia tool checks the signature against the package contents.
    foreach ($mod in $Selected) {
        $addons = Get-ChildPath $mod.FullName 'addons'
        Assert-NoReparseAncestor $addons
        if (!(Test-Path -LiteralPath $addons -PathType Container)) {
            Record $mod 'addons' 'No Addons directory' ''
            continue
        }
        $files = @(Get-ChildItem -LiteralPath $addons -Recurse -File)
        $packages = @($files | Where-Object { $_.Extension -in '.pbo','.ebo' })
        $signatures = @($files | Where-Object Extension -eq '.bisign')
        foreach ($pbo in $packages) {
            $prefix = $pbo.FullName + '.'
            $signed = $false
            $known = $false
            foreach ($sig in $signatures) {
                if (!$sig.FullName.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)) { continue }
                $signed = $true
                $fingerprint = Get-SignatureKeyHash $sig
                if (!$fingerprint) { Record $mod $sig.Name 'Unreadable signature' ''; continue }
                if ($installed.ContainsValue($fingerprint)) { $known = $true }
                else { Record $mod $sig.Name 'Untrusted signature key' $fingerprint }
            }
            if (!$signed) { Record $mod $pbo.Name 'Unsigned' '' }
            elseif (!$known) { Record $mod $pbo.Name 'No matching key' '' }
        }
        Record $mod 'addons' 'Inventory' "$($packages.Count) packages"
    }
    $results | Export-Csv -LiteralPath $Report -NoTypeInformation -Encoding UTF8
    Write-Host "Signature report: $Report"
    $results | Group-Object Status | ForEach-Object { Write-Host "$($_.Name): $($_.Count)" }
    if ($results | Where-Object { $_.Status -notin 'Already installed','Installed','Inventory' }) {
        Write-Warning 'Signature review required. Unapproved keys were not installed; no existing keys were removed.'
    }
    if (!$Checker) {
        Write-Warning 'Inventory only. No signature validity check. Supply -SignatureChecker with the path to DSCheckSignatures.exe for deep verification.'
        return
    }
    $deepLog = [IO.Path]::ChangeExtension($Report,'log')
    foreach ($mod in $Selected) {
        $addons = Get-ChildPath $mod.FullName 'addons'
        if (!(Test-Path -LiteralPath $addons -PathType Container)) { continue }
        & $Checker -deep $addons $KeyFolder | Out-File -LiteralPath $deepLog -Append -Encoding UTF8
        if ($LASTEXITCODE -ne 0) { Write-Warning "Review $($mod.Name) in $deepLog" }
    }
    Write-Host "Deep signature log: $deepLog"
}

function Read-Preset([string]$Path) {
    $settings = [Xml.XmlReaderSettings]::new()
    $settings.DtdProcessing = [Xml.DtdProcessing]::Prohibit
    $settings.XmlResolver = $null
    $reader = [Xml.XmlReader]::Create($Path, $settings)
    $doc = [Xml.XmlDocument]::new()
    $doc.XmlResolver = $null
    try { $doc.Load($reader) } finally { $reader.Dispose() }
    $seen = @{}
    foreach ($row in $doc.SelectNodes('//tr[@data-type="ModContainer"]')) {
        $nameNode = $row.SelectSingleNode('./td[@data-type="DisplayName"]')
        $link = $row.SelectSingleNode('.//a[@data-type="Link"]')
        if ($null -eq $nameNode) { throw 'Preset contains a mod with no display name.' }
        $display = $nameNode.InnerText.Trim()
        # Always exclude these two mods, even when extra exclusions are supplied.
        $normalizedDisplay = ($display -replace '^@', '' -replace '\s+', ' ').Trim()
        if ($normalizedDisplay -in @('TFAR Setter', 'CH View Distance') -or
            $ExcludedMods -contains $display -or $ExcludedMods -contains ('@' + $display)) {
            Write-Host "Excluded by configuration: $display"
            continue
        }
        if ($null -eq $link) { throw "Local/non-Workshop preset mod needs manual handling: $display" }
        $uri = [uri]$link.GetAttribute('href')
        if (-not $uri.IsAbsoluteUri -or $uri.Host -ne 'steamcommunity.com' -or
            $uri.Query -notmatch '(?:^|[?&])id=([1-9][0-9]*)(?:&|$)') {
            throw "Invalid Workshop link for: $display"
        }
        $id = $Matches[1]
        if ($seen.ContainsKey($id)) { continue }
        $seen[$id] = $true
        $safeName = ($display -replace '[^a-zA-Z0-9 _-]', '_').Trim()
        if ($safeName.Length -gt 70) { $safeName = $safeName.Substring(0,70) }
        [pscustomobject]@{ Id = $id; DisplayName = $display; Name = "@$safeName-$id"; FullName = '' }
    }
}

try {
    $runId = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N')
    if ([string]::IsNullOrWhiteSpace($BaseModsPath)) { $BaseModsPath = $PSScriptRoot }
    if ([string]::IsNullOrWhiteSpace($ParamOutputRoot)) { $ParamOutputRoot = Split-Path -Parent $BaseModsPath }
    foreach ($path in @($BaseModsPath, $ParamOutputRoot, $LogsPath)) {
        if ($path -notmatch '^[a-zA-Z]:[\\/]') { throw "Use an absolute local drive path: $path" }
        Assert-NoReparseAncestor $path
        [void][IO.Directory]::CreateDirectory($path)
    }
    $BaseModsPath = [IO.Path]::GetFullPath($BaseModsPath).TrimEnd('\')
    $ParamOutputRoot = [IO.Path]::GetFullPath($ParamOutputRoot).TrimEnd('\')
    $LogsPath = [IO.Path]::GetFullPath($LogsPath).TrimEnd('\')
    $errorLog = Get-ChildPath $LogsPath ('mod-error-' + $runId + '.log')
    Assert-ServerStopped
    if ([string]::IsNullOrWhiteSpace($PresetPath)) { $PresetPath = Select-PresetFile $BaseModsPath }
    $PresetPath = (Resolve-Path -LiteralPath $PresetPath).ProviderPath
    $mods = @(Read-Preset $PresetPath)
    if (-not $mods.Count) { throw 'Preset has no included Workshop mods.' }
    if ([string]::IsNullOrWhiteSpace($ModlistName)) {
        $suggested = Get-SuggestedModlist $PresetPath
        if ($suggested) {
            Write-Host "Suggested parameter file: $suggested.txt"
            $answer = Read-Host "Press Enter to use $suggested.txt, or enter another name without .txt"
            if ([string]::IsNullOrWhiteSpace($answer)) { $ModlistName = $suggested } else { $ModlistName = $answer }
        } else {
            $ModlistName = Read-Host 'Parameter file name, without .txt (examples: tae, tae501)'
        }
    }
    $ModlistName = $ModlistName.Trim()
    if ($ModlistName -notmatch '^[a-z0-9_-]{1,64}$' -or $ModlistName -match '^(con|prn|aux|nul|com[0-9]|lpt[0-9]|logs)$') {
        throw 'Use 1-64 letters, numbers, underscores or hyphens; reserved names are not allowed.'
    }
    $paramPath = Get-ChildPath $ParamOutputRoot ($ModlistName + '.txt')
    Assert-NoReparseAncestor $paramPath
    if ((Test-Path -LiteralPath $paramPath) -and -not (Test-Path -LiteralPath $paramPath -PathType Leaf)) { throw "Not a file: $paramPath" }
    $serverOnlyLines = @(Get-ServerOnlyParameters $ModlistName $ParamOutputRoot)
    $SteamCmdPath = (Get-Command $SteamCmdPath -CommandType Application).Source
    $steamCmdRoot = Split-Path -Parent $SteamCmdPath
    $WorkshopPath = Join-Path $steamCmdRoot 'steamapps\workshop\content\107410'
    Assert-NoReparseAncestor $WorkshopPath
    foreach ($path in @($BaseModsPath, $ParamOutputRoot, $LogsPath)) {
        if ($path -eq $WorkshopPath -or $path.StartsWith($WorkshopPath + '\', [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Output paths must not be inside the Workshop cache.'
        }
    }
    $lockPath = Get-ChildPath $BaseModsPath '.arma-mod-update.lock'
    Assert-NoReparseAncestor $lockPath
    $lock = [IO.File]::Open($lockPath, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    $cacheLockPath = Join-Path $steamCmdRoot '.arma-central-cache.lock'
    Assert-NoReparseAncestor $cacheLockPath
    $cacheLock = [IO.File]::Open($cacheLockPath, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    Write-Host "CENTRAL CACHE MODE: $WorkshopPath"
    Write-Host "Parameter file: $paramPath"
    Write-Host 'Shared mods update in place for all modlists. No mod copying or backup cleanup.'
    if ($ModlistName -eq 'tae') { Update-TaeAssignments $ParamOutputRoot }
    if ([string]::IsNullOrWhiteSpace($SteamUsername)) { $SteamUsername = Read-Host 'Steam login name' }
    if ($SteamUsername -notmatch '^[a-zA-Z0-9_]+$') { throw 'Invalid Steam login name.' }
    if ($UpdateArmaServer) {
        if ($ArmaServerPath -notmatch '^[a-zA-Z]:[\\/]') { throw 'Use an absolute Arma server installation path.' }
        $ArmaServerPath = [IO.Path]::GetFullPath($ArmaServerPath)
        Assert-NoReparseAncestor $ArmaServerPath
        if (-not (Test-Path -LiteralPath (Join-Path $ArmaServerPath 'arma3server_x64.exe') -PathType Leaf)) {
            throw "Existing Arma server executable not found in: $ArmaServerPath"
        }
    }
    Push-Location -LiteralPath $steamCmdRoot
    try {
        & $SteamCmdPath +login $SteamUsername +quit
        if ($LASTEXITCODE -ne 0) { throw 'SteamCMD login failed.' }
        if ($UpdateArmaServer) {
            Assert-ServerStopped
            Write-Host "Checking for Arma 3 dedicated server updates: $ArmaServerPath"
            $serverConfirmed = $false
            & $SteamCmdPath +force_install_dir $ArmaServerPath +login $SteamUsername +app_update 233780 +quit |
                ForEach-Object {
                    Write-Host $_
                    if ($_ -match "Success! App '233780' (fully installed|already up to date)") { $serverConfirmed = $true }
                }
            if ($LASTEXITCODE -ne 0 -or -not $serverConfirmed) {
                throw 'SteamCMD did not confirm the dedicated server update. Existing parameter file preserved.'
            }
        }
    } finally { Pop-Location }
    $jobPath = Get-ChildPath $LogsPath ('.steamcmd-' + $runId + '.txt')
    $steamLog = Get-ChildPath $LogsPath ('steamcmd-' + $runId + '.log')
    $job = @('@ShutdownOnFailedCommand 0', '@NoPromptForPassword 1', "login $SteamUsername")
    $job += @($mods | ForEach-Object { "workshop_download_item 107410 $($_.Id) validate" })
    $job += 'quit'
    [IO.File]::WriteAllLines($jobPath, [string[]]$job, [Text.UTF8Encoding]::new($false))
    Assert-ServerStopped
    $steamCode = Invoke-SteamDownload $SteamCmdPath $jobPath $steamLog $SteamTimeoutMinutes $mods
    $downloadResult = [IO.File]::ReadAllText($steamLog)
    if ($steamCode -ne 0) { Write-Warning "SteamCMD exit code $steamCode. Only confirmed items will be included." }
    $ready = [Collections.Generic.List[object]]::new()
    $failed = [Collections.Generic.List[object]]::new()
    foreach ($mod in $mods) {
        try {
            if ($downloadResult -notmatch ('Success\. Downloaded item\s+' + [regex]::Escape($mod.Id) + '(?![0-9])')) {
                throw "SteamCMD did not confirm download/validation. See $steamLog"
            }
            $mod.FullName = Get-ChildPath $WorkshopPath $mod.Id
            Assert-NoReparseAncestor $mod.FullName
            if (-not (Test-Path -LiteralPath $mod.FullName -PathType Container)) { throw 'Workshop cache folder is missing.' }
            $files = @(Get-ChildItem -LiteralPath $mod.FullName -File -Recurse -Force)
            if (-not $files.Count) { throw 'Workshop cache folder is empty.' }
            $ready.Add($mod)
        } catch {
            $failed.Add([pscustomobject]@{ Id=$mod.Id; DisplayName=$mod.DisplayName; Source=$mod.FullName; Reason=$_.Exception.Message })
            Write-Warning "SKIPPED: $($mod.DisplayName) [$($mod.Id)] - $($_.Exception.Message)"
        }
    }
    if ($failed.Count) {
        $reportPath = Get-ChildPath $LogsPath ('mod-failures-' + $ModlistName + '-' + $runId + '.csv')
        $failed | Export-Csv -LiteralPath $reportPath -NoTypeInformation -Encoding UTF8
        Write-Host "Skipped-mod report: $reportPath"
    }
    if (-not $ready.Count) { throw 'No mods validated. Existing parameter file preserved; the shared cache may have changed.' }
    if ($ModlistName -eq 'tae') {
        Assert-ServerStopped
        $auditPath = Get-ChildPath $LogsPath ("signature-audit-tae-$runId.csv")
        try {
            Invoke-KeyAudit $ready (Get-ChildPath $ParamOutputRoot 'Keys') (Join-Path $PSScriptRoot 'TAE-ApprovedKeys.csv') $auditPath $SignatureChecker (!$AuditKeysOnly -and !$failed.Count)
        } catch {
            Write-Warning "Signature audit incomplete: $($_.Exception.Message). Review keys before enforcing signatures."
        }
    }
    # Preserve preset order, one unquoted -mod=path; line per validated item.
    $lines = @($ready | ForEach-Object { '-mod=' + $_.FullName.Replace('\','/') + ';' })
    $lines += $serverOnlyLines
    $tempParam = Get-ChildPath $ParamOutputRoot ('.' + $ModlistName + '-' + $runId + '.tmp')
    $backupParam = Get-ChildPath $ParamOutputRoot ('.' + $ModlistName + '-' + $runId + '.bak')
    [IO.File]::WriteAllLines($tempParam, [string[]]$lines, [Text.UTF8Encoding]::new($false))
    $ready | Select-Object Id,DisplayName,FullName | Export-Csv -LiteralPath (Get-ChildPath $LogsPath ('mod-manifest-' + $ModlistName + '-' + $runId + '.csv')) -NoTypeInformation -Encoding UTF8
    Assert-ServerStopped
    Assert-NoReparseAncestor $paramPath
    if (Test-Path -LiteralPath $paramPath) {
        [IO.File]::Replace($tempParam, $paramPath, $backupParam)
        Write-Host "Previous parameter file: $backupParam"
    } else { Move-Item -LiteralPath $tempParam -Destination $paramPath }
    $exitCode = 0
    if ($failed.Count) { $exitCode = 2; Write-Warning "PARTIAL UPDATE: $($ready.Count) included, $($failed.Count) skipped. Review the report before starting the server." }
    else { Write-Host "COMPLETE: $($ready.Count) mods ready in the central cache." }
    Write-Host "Parameters: $paramPath"
    Write-Host 'Other parameter files were preserved. Shared mod contents may have changed for those presets too.'
} catch {
    $fatalError = $_
    Write-Host "ERROR: $($fatalError.Exception.Message)" -ForegroundColor Red
    if ($errorLog) {
        try { $fatalError | Format-List * -Force | Out-String | Out-File -LiteralPath $errorLog -Encoding UTF8 }
        catch { Write-Warning 'Could not write error log.' }
    }
} finally {
    if ($cacheLock) { $cacheLock.Dispose() }
    if ($lock) { $lock.Dispose() }
    if (-not $NoPause) { Read-Host 'Press Enter to close' | Out-Null }
}
exit $exitCode
