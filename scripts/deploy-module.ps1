param(
    [string]$Device = $env:ANDROID_MCP_DEVICE,
    [string]$ZipPath = "dist/androidmcp-magisk.zip"
)

$ErrorActionPreference = "Stop"

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$zip = Join-Path $repo $ZipPath

if (-not (Test-Path $zip)) {
    throw "Module zip not found: $zip. Run scripts/package-magisk.ps1 first."
}

$adbArgs = @()
if ($Device) {
    $adbArgs += @("-s", $Device)
}

& adb @adbArgs push $zip /sdcard/Download/androidmcp-magisk.zip
& adb @adbArgs shell su -c "magisk --install-module /sdcard/Download/androidmcp-magisk.zip"
Write-Host "Module installed. Reboot the device to activate service.sh."
