param(
    [switch]$Reload
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonPath = Join-Path $scriptDir ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonPath)) {
    Write-Error "Python virtual environment not found at $pythonPath"
}

Set-Location $scriptDir

$uvicornArgs = @(
    "-m", "uvicorn",
    "app.main:app",
    "--host", "127.0.0.1",
    "--port", "8000"
)

if ($Reload) {
    $uvicornArgs += "--reload"
}

& $pythonPath @uvicornArgs
