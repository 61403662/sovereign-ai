Set-Location $PSScriptRoot\..
& .\.venv\Scripts\python.exe -m sovereign_ai.ingest --status @args
exit $LASTEXITCODE