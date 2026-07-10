$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")

function First-ExistingPath {
    param([string[]]$Paths)
    foreach ($path in $Paths) {
        if ($path -and (Test-Path $path)) {
            return $path
        }
    }
    return $null
}

$AndroidSdkRoot = First-ExistingPath @(
    $env:ANDROID_SDK_ROOT,
    $env:ANDROID_HOME,
    "C:\Users\Administrator\AppData\Local\Android\Sdk"
)

$PythonExe = First-ExistingPath @(
    $env:ANDROID_MCP_PYTHON,
    "C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
    "C:\Users\Administrator\AppData\Local\Programs\Python\Python38\python.exe"
)

$AdbExe = First-ExistingPath @(
    $env:ANDROID_MCP_ADB,
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'platform-tools\adb.exe' })"
)

$CMakeExe = First-ExistingPath @(
    $env:ANDROID_MCP_CMAKE,
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'cmake\3.22.1\bin\cmake.exe' })"
)

$NinjaExe = First-ExistingPath @(
    $env:ANDROID_MCP_NINJA,
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'cmake\3.22.1\bin\ninja.exe' })"
)

$AndroidNdkRoot = First-ExistingPath @(
    $env:ANDROID_NDK_HOME,
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'ndk\28.2.13676358' })",
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'ndk\27.0.12077973' })",
    "$(if ($AndroidSdkRoot) { Join-Path $AndroidSdkRoot 'ndk\26.1.10909125' })"
)

$KotlincBat = First-ExistingPath @(
    $env:ANDROID_MCP_KOTLINC,
    "C:\Program Files\JetBrains\IntelliJ IDEA 2026.1\plugins\Kotlin\kotlinc\bin\kotlinc.bat"
)

$env:ANDROID_HOME = $AndroidSdkRoot
$env:ANDROID_SDK_ROOT = $AndroidSdkRoot
$env:ANDROID_NDK_HOME = $AndroidNdkRoot
$env:ANDROID_MCP_ADB = $AdbExe

function Assert-Tool {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    if (-not (Test-Path $Path)) {
        throw "$Name not found: $Path"
    }
}

Assert-Tool $PythonExe "Python"
Assert-Tool $AdbExe "ADB"
Assert-Tool $CMakeExe "CMake"
Assert-Tool $NinjaExe "Ninja"
Assert-Tool $AndroidNdkRoot "Android NDK"
Assert-Tool $KotlincBat "Kotlin compiler"
