[CmdletBinding()]
param(
    [string] $EngineRoot = $env:UE_5_9_ROOT,
    [string] $PythonExe = 'python.exe',
    [string] $BlenderExe,
    [switch] $RequireBuildTools,
    [switch] $SkipDxDiag
)

$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'This readiness check must be run on the Windows computer being assessed.'
}

if (-not $EngineRoot) {
    $epic = Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9' -ErrorAction SilentlyContinue
    $EngineRoot = if ($epic.InstalledDirectory) { $epic.InstalledDirectory }
        else { Join-Path $env:ProgramFiles 'Epic Games\UE_5.9' }
}
if (-not $BlenderExe) {
    $blender = Get-Command blender.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    $BlenderExe = $blender.Source
    if (-not $BlenderExe) {
        $install = Get-ChildItem (Join-Path $env:ProgramFiles 'Blender Foundation') -Directory -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending | Where-Object { Test-Path (Join-Path $_.FullName 'blender.exe') } | Select-Object -First 1
        if ($install) { $BlenderExe = Join-Path $install.FullName 'blender.exe' }
    }
}

$engineVersion = $null
$versionPath = Join-Path $EngineRoot 'Engine\Build\Build.version'
if (Test-Path -LiteralPath $versionPath) {
    $version = Get-Content -LiteralPath $versionPath -Raw | ConvertFrom-Json
    $engineVersion = "$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)"
}
$engineFiles = @('Engine\Binaries\Win64\UnrealEditor.exe', 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe',
    'Engine\Build\BatchFiles\Build.bat', 'Engine\Build\BatchFiles\RunUAT.bat')
$missingEngineFiles = @($engineFiles | Where-Object { -not (Test-Path -LiteralPath (Join-Path $EngineRoot $_)) })

$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vs = @()
if (Test-Path -LiteralPath $vswhere) {
    $vs = @(& $vswhere -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -format json |
        ConvertFrom-Json | Select-Object displayName, installationVersion, installationPath)
}
$compilers = @($vs | Where-Object { $_ -and $_.installationPath } | ForEach-Object {
    Get-ChildItem (Join-Path $_.installationPath 'VC\Tools\MSVC\*\bin\Hostx64\x64\cl.exe') -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty FullName
})
$kits = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue).KitsRoot10
$sdk = @()
if ($kits) {
    $sdk = @(Get-ChildItem (Join-Path $kits 'Include') -Directory -ErrorAction SilentlyContinue | Where-Object {
        (Test-Path (Join-Path $_.FullName 'um\Windows.h')) -and
        (Test-Path (Join-Path $kits "Lib\$($_.Name)\um\x64\kernel32.lib"))
    } | Select-Object -ExpandProperty Name)
}

$launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if ($launcher -and -not $PSBoundParameters.ContainsKey('PythonExe')) {
    $discoveredPython = & $launcher.Source -3.12 -c 'import sys; print(sys.executable)' 2>$null
    if ($LASTEXITCODE -eq 0 -and $discoveredPython) { $PythonExe = $discoveredPython }
}
$python = Get-Command $PythonExe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$pythonInfo = $null
$pythonOk = $false
if ($python) {
    $pythonInfo = & $python.Source -c 'import struct,sys; print(sys.executable,sys.version.split()[0],struct.calcsize("P")*8); sys.exit(sys.version_info[:2] != (3,12) or struct.calcsize("P") != 8)' 2>$null
    $pythonOk = $LASTEXITCODE -eq 0
}
$blenderVersion = if ($BlenderExe -and (Test-Path -LiteralPath $BlenderExe -PathType Leaf)) {
    & $BlenderExe --version | Select-Object -First 1
}
$git = Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
$gitVersion = $null
$lfsVersion = $null
if ($git) {
    $gitVersion = & $git.Source --version
    $lfsVersion = & $git.Source lfs version 2>$null
    if ($LASTEXITCODE -ne 0) { $lfsVersion = $null }
}

$display = @()
if (-not $SkipDxDiag) {
    $temp = Join-Path ([IO.Path]::GetTempPath()) ("Strancice-DxDiag-{0}.xml" -f [Guid]::NewGuid())
    try {
        $argument = '/whql:off /x "{0}"' -f $temp
        Start-Process dxdiag.exe -ArgumentList $argument -Wait
        if (Test-Path -LiteralPath $temp) {
            [xml] $report = Get-Content -LiteralPath $temp -Raw
            $display = @($report.DxDiag.DisplayDevices.DisplayDevice | Select-Object CardName, DedicatedMemory,
                SharedMemory, DriverVersion, FeatureLevels)
        }
    } catch {
        Write-Warning "DxDiag was unavailable: $_"
    } finally {
        if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp }
    }
}
$cpu = @(Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors)
$ram = [Math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
$volumes = @(Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, FileSystem, SizeRemaining)
$engineOk = $engineVersion -eq '5.9.0' -and $missingEngineFiles.Count -eq 0
$ready = [Environment]::Is64BitOperatingSystem -and $engineOk -and $compilers.Count -gt 0 -and
    $sdk.Count -gt 0 -and $pythonOk -and $blenderVersion -and $gitVersion -and $lfsVersion

[pscustomobject] @{
    Windows = [Environment]::OSVersion.VersionString
    Is64Bit = [Environment]::Is64BitOperatingSystem
    CPU = $cpu
    RAMGiB = $ram
    GPU = @(Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion)
    DxDiagGPU = $display
    Volumes = $volumes
    PhysicalDisks = @(Get-PhysicalDisk -ErrorAction SilentlyContinue | Select-Object FriendlyName, MediaType, Size)
    UnrealRoot = $EngineRoot
    UnrealVersion = $engineVersion
    MissingUnrealFiles = $missingEngineFiles
    VisualStudio = $vs
    MSVC = $compilers
    WindowsSDK = $sdk
    Blender = $blenderVersion
    BlenderPath = $BlenderExe
    Python312x64 = $pythonOk
    Python = $pythonInfo
    Git = $gitVersion
    GitPath = $git.Source
    GitLFS = $lfsVersion
    ToolsDetected = [bool] $ready
} | ConvertTo-Json -Depth 6

if ($RequireBuildTools -and -not $ready) {
    exit 1
}
