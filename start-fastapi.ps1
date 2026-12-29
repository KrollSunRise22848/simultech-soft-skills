$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot 'fastapi-app\.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found. Install requirements first.'
}
Push-Location (Join-Path $PSScriptRoot 'fastapi-app')
try {
    & $python -m uvicorn main:app --host 127.0.0.1 --port 8000
    if ($LASTEXITCODE -ne 0) { throw 'FastAPI stopped with an error.' }
} finally {
    Pop-Location
}
