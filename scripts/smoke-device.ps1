param(
    [string]$Device = $env:ANDROID_MCP_DEVICE,
    [string]$Package = "android"
)

$ErrorActionPreference = "Stop"

$adbArgs = @()
if ($Device) {
    $adbArgs += @("-s", $Device)
}

function Invoke-AdbShell {
    param([string]$Command)
    & adb @adbArgs shell $Command
}

function Invoke-AndroidMcpRequest {
    param([string]$Json)
    $escaped = $Json.Replace("'", "'\''")
    Invoke-AdbShell "su -c `"ANDROID_MCP_REQUEST='$escaped' /data/adb/modules/androidmcp/bin/androidmcpctl request`""
}

Write-Host "== adb devices =="
& adb devices -l

Write-Host "`n== androidmcpctl status =="
Invoke-AdbShell "su -c /data/adb/modules/androidmcp/bin/androidmcpctl status"

Write-Host "`n== capabilities =="
Invoke-AndroidMcpRequest '{"method":"zygisk.get_capabilities","params":{}}'

Write-Host "`n== selinux =="
Invoke-AndroidMcpRequest '{"method":"zygisk.get_selinux","params":{}}'

Write-Host "`n== package info: $Package =="
$packageJson = "{`"method`":`"app.get_package_info`",`"params`":{`"package`":`"$Package`"}}"
Invoke-AndroidMcpRequest $packageJson
