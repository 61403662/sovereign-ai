# Restore eval-aligned 来料检验样例 from data/samples -> data/raw, then re-ingest.
$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root
$src = Join-Path $root "data\samples\incoming-inspection-sample.md"
$dst = Join-Path $root "data\raw\incoming-inspection-sample.md"
if (-not (Test-Path $src)) { throw "Missing $src" }
Copy-Item -Force $src $dst
Write-Host "Restored $dst from samples (5 件 line intact)." -ForegroundColor Green
$ingest = Join-Path $root "scripts\ingest.ps1"
if (Test-Path $ingest) {
    & $ingest
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host "Re-ingest OK." -ForegroundColor Green
}
exit 0