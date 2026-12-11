# Restore incoming-inspection-sample.md from data/samples (ASCII script; UTF-8 files).
$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root
$src = Join-Path $root "data\samples\incoming-inspection-sample.md"
$dst = Join-Path $root "data\raw\incoming-inspection-sample.md"
if (-not (Test-Path $src)) { throw "Missing sample md" }
Copy-Item -Force $src $dst
Write-Host "Restored incoming-inspection-sample.md from data\samples (eval L2 aligned)." -ForegroundColor Green
$ingest = Join-Path $root "scripts\ingest.ps1"
if (Test-Path $ingest) {
    & $ingest
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host "Re-ingest OK." -ForegroundColor Green
}
exit 0