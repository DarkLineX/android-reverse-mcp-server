param(
    [string]$OutputPath = "dist/androidmcp-magisk.zip"
)

$ErrorActionPreference = "Stop"

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$module = Join-Path $repo "android-zygisk/module"
$output = Join-Path $repo $OutputPath
$outputDir = Split-Path $output -Parent

if (-not (Test-Path $module)) {
    throw "Module directory not found: $module"
}

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null
if (Test-Path $output) {
    Remove-Item -LiteralPath $output -Force
}

Compress-Archive -Path (Join-Path $module "*") -DestinationPath $output -Force
Write-Host "Wrote $output"
