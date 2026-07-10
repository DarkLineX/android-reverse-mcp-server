param(
    [string]$Abi = "arm64-v8a",
    [string]$AndroidPlatform = "android-26"
)

. (Join-Path $PSScriptRoot "env.ps1")

$ErrorActionPreference = "Stop"

$buildDir = Join-Path $RepoRoot "build\native\$Abi"
$sourceDir = Join-Path $RepoRoot "android-zygisk\native"
$outputSo = Join-Path $buildDir "libandroidmcp_zygisk.so"
$moduleSo = Join-Path $RepoRoot "android-zygisk\module\zygisk\$Abi.so"

New-Item -ItemType Directory -Force -Path $buildDir | Out-Null

& $CMakeExe `
    -S $sourceDir `
    -B $buildDir `
    -G Ninja `
    "-DCMAKE_TOOLCHAIN_FILE=$AndroidNdkRoot\build\cmake\android.toolchain.cmake" `
    "-DCMAKE_MAKE_PROGRAM=$NinjaExe" `
    "-DANDROID_ABI=$Abi" `
    "-DANDROID_PLATFORM=$AndroidPlatform"

& $CMakeExe --build $buildDir --config Release

if (-not (Test-Path $outputSo)) {
    throw "Native output not found: $outputSo"
}

Copy-Item -LiteralPath $outputSo -Destination $moduleSo -Force
Write-Host "Native build passed: $moduleSo"
