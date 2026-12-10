# P1 / 024 专题：微调前提 — Deploy 上验收「索引 + SQL + eval」基线（未训 LoRA 前必过）
# Usage:  cd E:\sovereign-ai-repo; .\scripts\deploy-verify-p1-baseline.ps1
#         .\scripts\deploy-verify-p1-baseline.ps1 -SkipEval   # preflight+health+ingest-status only

param([switch]$SkipEval)

$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root

function Invoke-Step {
    param([string]$Name, [scriptblock]$Block)
    Write-Host "`n=== $Name ===" -ForegroundColor Cyan
    & $Block
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed ($Name), exit $LASTEXITCODE"
    }
    Write-Host "OK: $Name" -ForegroundColor Green
}

Write-Host "Repo: $root"
Write-Host "P1 baseline: preflight -> health -> ingest-status -> eval-all (proves SQL/RAG gate before any fine-tune)."

Invoke-Step "preflight" { & (Join-Path $root "scripts\sovereign-preflight.ps1") }
Invoke-Step "health" { & (Join-Path $root "scripts\sovereign-health.ps1") }

$ingest = Join-Path $root "scripts\ingest-status.ps1"
if (Test-Path $ingest) {
    Invoke-Step "ingest-status" { & $ingest }
} else {
    Write-Host "SKIP: ingest-status.ps1 not found" -ForegroundColor Yellow
}

if ($SkipEval) {
    Write-Host "`nSkipEval: eval-all skipped (use full run before claiming P1 gate passed)." -ForegroundColor Yellow
} else {
    Invoke-Step "eval-all" { & (Join-Path $root "scripts\eval-all.ps1") }
}

Write-Host "`nP1 baseline verification PASSED." -ForegroundColor Green
Write-Host "Archive: note date, git rev, models.yaml chat model, eval-all output for 024 / future LoRA compare."
exit 0