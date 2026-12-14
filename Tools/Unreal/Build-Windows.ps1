[CmdletBinding()]
param(
    [string] $EngineRoot,
    [string] $BlenderExe,
    [string] $PythonExe = 'python.exe',
    [string] $OutputDirectory,
    [switch] $CompileOnly,
    [switch] $PrepareOnly,
    [switch] $BaselineOnly,
    [switch] $SkipWide,
    [switch] $Lightweight,
    [switch] $SkipCompleteWorld,
    [switch] $RunAutomation,
    [switch] $Launch
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Require-File([string] $Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Missing required file: $Path"
    }
}

function Invoke-Checked([string] $Executable, [string[]] $ToolArguments) {
    Write-Host "Running $(Split-Path -Leaf $Executable)"
    & $Executable @ToolArguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Executable exited with code $LASTEXITCODE."
    }
}

if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'Windows x64 with Unreal Engine 5.9.0 and the Visual Studio C++ toolchain is required.'
}
if (-not [Environment]::Is64BitOperatingSystem) {
    throw 'Windows x64 is required.'
}
if ($PrepareOnly -and $Launch) {
    throw '-Launch requires packaging. Remove -PrepareOnly to launch the built game.'
}
if ($CompileOnly -and ($PrepareOnly -or $BaselineOnly -or $SkipWide -or $Lightweight -or $SkipCompleteWorld -or $RunAutomation -or $Launch)) {
    throw '-CompileOnly cannot be combined with map preparation, automation, or launch flags.'
}

if ($Lightweight) {
    $BaselineOnly = $true
    $SkipWide = $true
    $SkipCompleteWorld = $true
}
if ($BaselineOnly -and -not ($PrepareOnly -or $Lightweight)) {
    throw '-BaselineOnly creates the original comparison map. Use it with -PrepareOnly. The full build packages both detail maps.'
}

if (-not $EngineRoot) { $EngineRoot = $env:UE_5_9_ROOT }
if (-not $EngineRoot) {
    $epic = Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    if ($epic -and $epic.PSObject.Properties['InstalledDirectory']) {
        $EngineRoot = $epic.InstalledDirectory
    } else {
        $EngineRoot = Join-Path $env:ProgramFiles 'Epic Games\UE_5.9'
    }
}
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$project = Join-Path $repo 'Unreal/StranciceOpenWorld.uproject'
$editor = Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor.exe'
$editorCmd = Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$ubt = Join-Path $EngineRoot 'Engine/Build/BatchFiles/Build.bat'
$uat = Join-Path $EngineRoot 'Engine/Build/BatchFiles/RunUAT.bat'
$buildVersion = Join-Path $EngineRoot 'Engine/Build/Build.version'
foreach ($file in @($project, $editor, $editorCmd, $ubt, $uat, $buildVersion)) {
    Require-File $file
}
$version = Get-Content -LiteralPath $buildVersion -Raw | ConvertFrom-Json
if ($version.MajorVersion -ne 5 -or $version.MinorVersion -ne 9 -or $version.PatchVersion -ne 0) {
    throw "Expected UE 5.9.0, found $($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)."
}
if (-not $CompileOnly) {
    if (-not $BlenderExe) {
        $command = Get-Command blender.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($command) {
            $BlenderExe = $command.Source
        } else {
            $install = Get-ChildItem (Join-Path $env:ProgramFiles 'Blender Foundation') -Directory -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending | Where-Object { Test-Path (Join-Path $_.FullName 'blender.exe') } |
                Select-Object -First 1
            if ($install) { $BlenderExe = Join-Path $install.FullName 'blender.exe' }
        }
        if (-not $BlenderExe) { throw 'Blender was not discovered. Provide -BlenderExe.' }
    }
    Require-File $BlenderExe
    $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($launcher -and -not $PSBoundParameters.ContainsKey('PythonExe')) {
        $discoveredPython = & $launcher.Source -3.12 -c 'import sys; print(sys.executable)' 2>$null
        if ($LASTEXITCODE -eq 0 -and $discoveredPython) { $PythonExe = $discoveredPython }
    }
    $python = (Get-Command $PythonExe -CommandType Application | Select-Object -First 1).Source
    Invoke-Checked $python @('-c', 'import struct,sys; assert sys.version_info[:2] == (3,12) and struct.calcsize(''P'') == 8, ''Use Python 3.12 x64''')
}

$saved = Join-Path $repo 'Unreal/Saved/Strancice'
$geo = Join-Path $saved 'Geo'
$visual = Join-Path $saved 'Visual'
$venv = Join-Path $saved 'Python312'
$venvPython = Join-Path $venv 'Scripts/python.exe'
$marker = Join-Path $saved 'playable_import.ok'
$geoRoot = Join-Path $repo 'Geo/Processed'
$baselinePackage = '/Game/Strancice/Maps/L_Strancice_GeoTest'
$visualPackage = '/Game/Strancice/Maps/L_Strancice_VisualTest'
$visualMap = Join-Path $repo 'Unreal/Content/Strancice/Maps/L_Strancice_VisualTest.umap'
$visualMarker = Join-Path $saved 'visual_import.ok'
$completePackage = '/Game/Strancice/Maps/L_Strancice_CompleteWorld'
$completeMarker = Join-Path $saved 'complete_import.ok'
$includeComplete = -not ($BaselineOnly -or $SkipCompleteWorld)
$detailMap = Join-Path $repo 'Unreal/Content/Strancice/Maps/L_Strancice_GeoTest.umap'
$wideMap = Join-Path $repo 'Unreal/Content/Strancice/Maps/L_Strancice_WideTest.umap'
$buildId = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')
$logDir = Join-Path $saved "Logs/$buildId"
$common = @('-unattended', '-nop4', '-nosplash', '-NoSound')
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

Invoke-Checked $ubt @('StranciceOpenWorldEditor', 'Win64', 'Development', "-Project=$project", '-WaitMutex',
    '-NoHotReloadFromIDE', "-Log=$(Join-Path $logDir 'UBT-Editor.log')")
if ($CompileOnly) {
    Invoke-Checked $ubt @('StranciceOpenWorld', 'Win64', 'Development', "-Project=$project", '-WaitMutex',
        "-Log=$(Join-Path $logDir 'UBT-Game.log')")
    Write-Host "Compilation logs: $logDir"
    return
}

if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    Invoke-Checked $python @('-m', 'venv', $venv)
}
Invoke-Checked $venvPython @('-m', 'pip', 'install', '--disable-pip-version-check', '-r',
    (Join-Path $PSScriptRoot 'requirements.txt'))
Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'prepare_world.py'), '--output', $geo)

$blenderOptions = @('-b', '--factory-startup', '--python-exit-code', '1')
Invoke-Checked $BlenderExe ($blenderOptions + @('--python',
    (Join-Path $repo 'Tools/Blender/export_road_meshes.py'), '--', '--geo-dir', $geo))
Invoke-Checked $BlenderExe ($blenderOptions + @('--python',
    (Join-Path $repo 'Tools/Blender/export_prototype_vehicle.py'), '--', '--output', $saved))

if (-not $BaselineOnly) {
    $environmentPlan = Join-Path $saved 'EnvironmentPlan.json'
    Invoke-Checked $venvPython @((Join-Path $repo 'Tools/Blender/Environment/prepare_geo.py'),
        '--codex-geo', $geo, '--plan', $environmentPlan, '--geojson', (Join-Path $saved 'EnvironmentPlacements.geojson'))
    Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'prepare_visual.py'), '--output', $visual,
        '--environment-plan', $environmentPlan)
    Invoke-Checked $BlenderExe ($blenderOptions + @('--python',
        (Join-Path $repo 'Tools/Blender/export_shells.py'), '--',
        '--shells', (Join-Path $visual 'building_shells.json'), '--output', (Join-Path $visual 'Background')))
}

if ($includeComplete) {
    Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'living_asset_source.py'))
    Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'prepare_road_network.py'), '--verify')
    Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'prepare_transit_services.py'), '--verify')
    $complete = Join-Path $saved 'CompleteWorld'
    $snapshot = Join-Path $repo 'Geo/CompleteWorld/.Strancice_BuildWorld.blend'
    Invoke-Checked $venvPython @((Join-Path $repo 'Tools/Blender/CompleteWorld/package_scene.py'), '--file', $snapshot)
    Invoke-Checked $BlenderExe (@('-b', $snapshot, '--factory-startup', '--python-exit-code', '1', '--python',
        (Join-Path $repo 'Tools/Blender/CompleteWorld/export_unreal_layers.py'), '--', '--out', $complete))
    Invoke-Checked $venvPython @((Join-Path $PSScriptRoot 'prepare_complete_content.py'), '--out', $complete)
    Invoke-Checked $BlenderExe ($blenderOptions + @('--python',
        (Join-Path $PSScriptRoot 'export_life_assets.py'), '--', '--out', (Join-Path $saved 'Life')))
    Invoke-Checked $BlenderExe ($blenderOptions + @('--python',
        (Join-Path $PSScriptRoot 'export_living_parts.py'), '--', '--out', (Join-Path $saved 'LivingAssets'),
        '--world', $snapshot))
}

Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=detail', "-GeoRoot=$geoRoot", '-NullRHI',
    "-abslog=$(Join-Path $logDir 'Landscape-Detail.log')") + $common)
Require-File $detailMap
if (-not $SkipWide) {
    Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=wide', "-GeoRoot=$geoRoot", '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Landscape-Wide.log')") + $common)
    Require-File $wideMap
}

if (Test-Path -LiteralPath $marker) {
    Remove-Item -LiteralPath $marker
}
$importer = Join-Path $PSScriptRoot 'prepare_playable.py'
Invoke-Checked $editorCmd (@($project, $baselinePackage, "-ExecutePythonScript=$importer", '-NullRHI',
    "-abslog=$(Join-Path $logDir 'Playable-Import.log')") + $common)
Require-File $marker
if ((Get-Content -LiteralPath $marker -Raw).Trim() -ne $baselinePackage) {
    throw "The import did not confirm $baselinePackage. See $logDir."
}

if (-not $BaselineOnly) {
    Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=visual', "-GeoRoot=$geoRoot", '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Landscape-Visual.log')") + $common)
    Require-File $visualMap
    if (Test-Path -LiteralPath $visualMarker) {
        Remove-Item -LiteralPath $visualMarker
    }
    Invoke-Checked $editorCmd (@($project, $visualPackage, "-ExecutePythonScript=$importer", '-StranciceVisual', '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Visual-Import.log')") + $common)
    Require-File $visualMarker
    if ((Get-Content -LiteralPath $visualMarker -Raw).Trim() -ne $visualPackage) {
        throw "The import did not confirm $visualPackage. See $logDir."
    }
}

if ($includeComplete) {
    Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=complete', '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Complete-Map.log')") + $common)
    if (Test-Path -LiteralPath $completeMarker) { Remove-Item -LiteralPath $completeMarker }
    $completeImporter = Join-Path $PSScriptRoot 'import_complete_world.py'
    Invoke-Checked $editorCmd (@($project, $completePackage, "-ExecutePythonScript=$completeImporter", '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Complete-Import.log')") + $common)
    Require-File $completeMarker
    if ((Get-Content -LiteralPath $completeMarker -Raw).Trim() -ne $completePackage) {
        throw "The import did not confirm $completePackage. See $logDir."
    }
    Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=complete', '-EnableCompleteStreaming', '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Complete-Streaming.log')") + $common)
    Invoke-Checked $editorCmd (@($project, '-run=StranciceTerrain', '-Area=complete', '-VerifyOnly', '-NullRHI',
        "-abslog=$(Join-Path $logDir 'Complete-Verify.log')") + $common)
}

if ($RunAutomation) {
    $reports = Join-Path $logDir 'Automation'
    $testMap = if ($BaselineOnly) { $baselinePackage } else { $visualPackage }
    $testFilter = if ($BaselineOnly) { 'Strancice.Editor.PlayableMap' } else { 'Strancice' }
    $auditArgs = @()
    if ($includeComplete) { $auditArgs += '-StranciceAuditComplete' }
    Invoke-Checked $editorCmd (@($project, $testMap, '-NullRHI', "-ExecCmds=Automation RunTests $testFilter",
        '-TestExit=Automation Test Queue Empty', "-ReportExportPath=$reports",
        "-abslog=$(Join-Path $logDir 'Automation.log')") + $auditArgs + $common)
    $index = Join-Path $reports 'index.json'
    Require-File $index
    $report = Get-Content -LiteralPath $index -Raw | ConvertFrom-Json
    if ($report.failed -ne 0 -or $report.notRun -ne 0 -or ($report.succeeded + $report.succeededWithWarnings) -lt 1) {
        throw "The Strancice automation tests did not pass. See $index."
    }
}

Write-Host "Import logs: $logDir"
if ($PrepareOnly) {
    return
}

if (-not $OutputDirectory) {
    $OutputDirectory = Join-Path $env:LOCALAPPDATA 'Strancice\Builds'
}
$OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
$release = Join-Path $OutputDirectory $buildId
$archive = Join-Path $release 'Distribution'
New-Item -ItemType Directory -Path $archive | Out-Null
$maps = @($baselinePackage)
if (-not $BaselineOnly) { $maps += $visualPackage }
if ($includeComplete) { $maps += $completePackage }
Invoke-Checked $uat @('BuildCookRun', "-project=$project", '-noP4', '-unattended', '-platform=Win64',
    '-clientconfig=Development', "-map=$($maps -join '+')", '-build', '-cook', '-stage', '-pak', '-iostore', '-package',
    '-archive', "-archivedirectory=$archive", "-abslog=$(Join-Path $logDir 'UAT-Win64.log')")
$exe = Join-Path $archive 'Windows/StranciceOpenWorld.exe'
Require-File $exe
$paks = Join-Path $archive 'Windows/StranciceOpenWorld/Content/Paks'
if (-not (Get-ChildItem -LiteralPath $paks -Filter '*.utoc' -File | Select-Object -First 1)) {
    throw "No cooked IoStore package in $paks."
}
Copy-Item -LiteralPath (Join-Path $repo 'THIRD_PARTY_LICENSES.md') -Destination (Split-Path -Parent $exe)

$launcherDir = Split-Path -Parent $exe
$lightArgs = "$baselinePackage -StranciceUltraLow -d3d11 -windowed -ResX=1280 -ResY=720"
$exeCommand = '"%~dp0StranciceOpenWorld.exe" '
Set-Content (Join-Path $launcherDir 'Play Centre Ultra Low.cmd') -Encoding Ascii -Value @('@echo off', "$exeCommand$lightArgs")
if ($includeComplete) {
    Set-Content (Join-Path $launcherDir 'Play Complete World.cmd') -Encoding Ascii -Value @('@echo off', "$exeCommand$completePackage")
}
if (-not $BaselineOnly) {
    Set-Content (Join-Path $launcherDir 'Play Visual Centre.cmd') -Encoding Ascii -Value @('@echo off', "$exeCommand$visualPackage")
}
$profile = if ($Lightweight) { 'Centre-UltraLow' } else { 'Full' }
$zip = Join-Path $release "StranciceOpenWorld-Windows-x64-Development-$profile.zip"
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    (Split-Path -Parent $exe), $zip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
Write-Host "Win64 Development: $zip"
Get-FileHash -LiteralPath $zip -Algorithm SHA256
if ($Launch) {
    $play = if ($Lightweight) { $lightArgs } elseif ($includeComplete) { $completePackage } else { $visualPackage }
    Start-Process -FilePath $exe -WorkingDirectory $launcherDir -ArgumentList "$play -log"
}
