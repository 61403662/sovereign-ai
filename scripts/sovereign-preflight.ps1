$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..
& .\.venv\Scripts\python.exe -m sovereign_ai.preflight @args
exit $LASTEXITCODE