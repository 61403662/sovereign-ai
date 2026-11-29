$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
$env:SOVEREIGN_AUTO_COMPOUND = "1"
& .\.venv\Scripts\python.exe -m sovereign_ai.eval eval\auto_compound_qa.example.jsonl @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }