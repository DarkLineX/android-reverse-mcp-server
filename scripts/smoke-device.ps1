param(
    [string]$Device = $env:ANDROID_MCP_DEVICE,
    [string]$Package = "android"
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "env.ps1")

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$smokeScript = Join-Path $repo "scripts/device-smoke.sh"

$adbArgs = @()
if ($Device) {
    $adbArgs += @("-s", $Device)
}

function Invoke-AdbShell {
    param([string]$Command)
    & $AdbExe @adbArgs shell $Command
}

Write-Host "== adb devices =="
& $AdbExe devices -l

Write-Host "`n== push smoke script =="
& $AdbExe @adbArgs push $smokeScript /data/local/tmp/androidmcp-smoke.sh
if ($LASTEXITCODE -ne 0) {
    throw "adb push smoke script failed with exit code $LASTEXITCODE"
}

Invoke-AdbShell "chmod 755 /data/local/tmp/androidmcp-smoke.sh"

Write-Host "`n== AndroidMcp device smoke =="
& $AdbExe @adbArgs shell su -c /system/bin/sh /data/local/tmp/androidmcp-smoke.sh $Package
if ($LASTEXITCODE -ne 0) {
    throw "device smoke failed with exit code $LASTEXITCODE"
}
