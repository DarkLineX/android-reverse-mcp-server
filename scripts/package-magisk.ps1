$ErrorActionPreference = "Stop"

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$module = Join-Path $repo "android-zygisk/module"
$moduleProp = Join-Path $module "module.prop"

if (-not (Test-Path $moduleProp)) {
    throw "module.prop not found: $moduleProp"
}

$versionLine = Get-Content $moduleProp | Where-Object { $_ -match '^version=' } | Select-Object -First 1
if (-not $versionLine) {
    throw "version= not found in $moduleProp"
}

$version = ($versionLine -replace '^version=', '').Trim()
$OutputPath = "dist/AndroidMcp_APatch_Zygisk_$version.zip"
$output = Join-Path $repo $OutputPath
$outputDir = Split-Path $output -Parent

if (-not (Test-Path $module)) {
    throw "Module directory not found: $module"
}

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null
if (Test-Path $output) {
    Remove-Item -LiteralPath $output -Force
}

Push-Location $module
try {
    Compress-Archive -Path * -DestinationPath $output -Force
}
finally {
    Pop-Location
}

Write-Host "Wrote $output"
