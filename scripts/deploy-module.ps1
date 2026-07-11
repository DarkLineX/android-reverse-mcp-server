param(
    [string]$Device = $env:ANDROID_MCP_DEVICE,
    [string]$ZipPath = "dist/androidmcp-magisk.zip",
    [ValidateSet("manual", "magisk")]
    [string]$InstallMode = "manual"
)

$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "env.ps1")

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$zip = Join-Path $repo $ZipPath

if (-not (Test-Path $zip)) {
    throw "Module zip not found: $zip. Run scripts/package-magisk.ps1 first."
}

$adbArgs = @()
if ($Device) {
    $adbArgs += @("-s", $Device)
}

& $AdbExe @adbArgs push $zip /sdcard/Download/androidmcp-magisk.zip
if ($LASTEXITCODE -ne 0) {
    throw "adb push failed with exit code $LASTEXITCODE"
}

if ($InstallMode -eq "magisk") {
    & $AdbExe @adbArgs shell su -c "magisk --install-module /sdcard/Download/androidmcp-magisk.zip"
    if ($LASTEXITCODE -ne 0) {
        throw "magisk --install-module failed with exit code $LASTEXITCODE"
    }
    Write-Host "Module installed through Magisk CLI. Reboot the device to activate service.sh."
    exit 0
}

$moduleDir = Join-Path $repo "android-zygisk/module"
$installScript = Join-Path $repo "scripts/device-install-module.sh"

& $AdbExe @adbArgs shell rm -rf /data/local/tmp/androidmcp-module
& $AdbExe @adbArgs push $moduleDir /data/local/tmp/androidmcp-module
if ($LASTEXITCODE -ne 0) {
    throw "adb push module directory failed with exit code $LASTEXITCODE"
}

& $AdbExe @adbArgs push $installScript /data/local/tmp/device-install-module.sh
if ($LASTEXITCODE -ne 0) {
    throw "adb push install script failed with exit code $LASTEXITCODE"
}

& $AdbExe @adbArgs shell chmod 755 /data/local/tmp/device-install-module.sh
& $AdbExe @adbArgs shell su -c /system/bin/sh /data/local/tmp/device-install-module.sh
if ($LASTEXITCODE -ne 0) {
    throw "manual module install failed with exit code $LASTEXITCODE"
}

Write-Host "Module installed through manual APatch/FolkPatch-compatible module directory. Reboot the device to activate service.sh."
