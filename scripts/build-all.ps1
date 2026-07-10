. (Join-Path $PSScriptRoot "env.ps1")

$ErrorActionPreference = "Stop"

& (Join-Path $PSScriptRoot "build-python.ps1")
& (Join-Path $PSScriptRoot "build-service.ps1")
& (Join-Path $PSScriptRoot "build-native.ps1")
& (Join-Path $PSScriptRoot "package-magisk.ps1")

Write-Host "Build all passed"
