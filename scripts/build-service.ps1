. (Join-Path $PSScriptRoot "env.ps1")

$ErrorActionPreference = "Stop"

$sourceRoot = Join-Path $RepoRoot "android-zygisk\service\app\src\main\java"
$buildDir = Join-Path $RepoRoot "build\service"
$outputJar = Join-Path $buildDir "androidmcp-service.jar"

New-Item -ItemType Directory -Force -Path $buildDir | Out-Null

$sources = Get-ChildItem -Recurse -File $sourceRoot -Filter *.kt | Select-Object -ExpandProperty FullName
if (-not $sources) {
    throw "No Kotlin sources found under $sourceRoot"
}

& $KotlincBat @sources -d $outputJar

if (-not (Test-Path $outputJar)) {
    throw "Kotlin service jar not found: $outputJar"
}

Write-Host "Kotlin service compile passed: $outputJar"
