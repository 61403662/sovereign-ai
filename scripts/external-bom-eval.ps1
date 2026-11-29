$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
$Db = Join-Path $Root "data\samples\fan\fan_bom.external.example.db"
if (-not (Test-Path $Db)) {
    & $PSScriptRoot\build-external-bom-demo.ps1
}
$env:SOVEREIGN_BOM_DB = $Db
& .\.venv\Scripts\python.exe -m sovereign_ai.eval eval\external_bom_qa.example.jsonl @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }