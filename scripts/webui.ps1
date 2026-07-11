. (Join-Path $PSScriptRoot "env.ps1")

$ErrorActionPreference = "Stop"

Push-Location (Join-Path $RepoRoot "server")
try {
    & $PythonExe -m android_mcp web
}
finally {
    Pop-Location
}
