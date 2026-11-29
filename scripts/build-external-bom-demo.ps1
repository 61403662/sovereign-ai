$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
& .\.venv\Scripts\python.exe $PSScriptRoot\build_external_bom_demo.py @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }