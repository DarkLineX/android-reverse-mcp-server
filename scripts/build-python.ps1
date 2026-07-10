. (Join-Path $PSScriptRoot "env.ps1")

$ErrorActionPreference = "Stop"

Push-Location (Join-Path $RepoRoot "server")
try {
    & $PythonExe -m compileall -q android_mcp tests
    Write-Host "Python compileall passed"
}
finally {
    Pop-Location
}
