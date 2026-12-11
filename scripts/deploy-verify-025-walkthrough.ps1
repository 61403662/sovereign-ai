# 025 专题 · Deploy 例 1～4 + 探针 A/B（自动复原 config/raw，末尾复跑 P1 baseline）
# Usage:  cd E:\sovereign-ai-repo; .\scripts\deploy-verify-025-walkthrough.ps1
# Log:    .\scripts\deploy-verify-025-walkthrough.ps1 *> storage\logs\025-walkthrough-last.txt

param(
    [switch]$SkipFinalBaseline,
    [string]$LogPath = ""
)

$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Missing $py" }

$rawMd = Join-Path $root "data\raw\incoming-inspection-sample.md"
$probeSrc = Join-Path $root "data\samples\p1-synthetic-train-rule.md"
$probeRaw = Join-Path $root "data\raw\p1-synthetic-train-rule.md"

function Write-Banner($msg) {
    Write-Host "`n========== $msg ==========" -ForegroundColor Cyan
}

function Invoke-PyEval($rel) {
    & $py -m sovereign_ai.eval $rel
    if ($LASTEXITCODE -ne 0) { throw "eval failed: $rel" }
}

function Get-RagProbeDist($question) {
    $json = & $py -m sovereign_ai.ask.rag_probe $question 2>&1 | Out-String
    $obj = $json | ConvertFrom-Json
    if (-not $obj.ok) { throw "rag_probe failed: $question" }
    return [double]$obj.top_distance
}

$l2Q = "每批尺寸抽检至少几件？"
$marsQ = "火星上风机检验标准是什么？"

# --- EX1 · stale + re-ingest -----------------------------------------------
Write-Banner "025 EX1 re-ingest (5 -> 6 -> restore 5)"
if (-not (Test-Path $rawMd)) { throw "Missing $rawMd" }
$ex1Backup = Get-Content -Raw -Encoding UTF8 $rawMd
$ex1Edited = $ex1Backup -replace "每批至少抽检 5 件", "每批至少抽检 6 件"
if ($ex1Edited -eq $ex1Backup) { throw "EX1: could not find '5 件' line to edit" }
Set-Content -Path $rawMd -Value $ex1Edited -Encoding UTF8
& (Join-Path $root "scripts\ingest-status.ps1")
Write-Host "EX1: expect stale_on_disk for incoming-inspection-sample.md above" -ForegroundColor Yellow
& $py -m sovereign_ai.ingest | Out-Null
if ($LASTEXITCODE -ne 0) { throw "EX1 ingest after edit failed" }
& $py -m sovereign_ai.ask $l2Q
Write-Host "EX1: ask after re-ingest should mention 6 件" -ForegroundColor Yellow
Set-Content -Path $rawMd -Value $ex1Backup -Encoding UTF8
& $py -m sovereign_ai.ingest | Out-Null
if ($LASTEXITCODE -ne 0) { throw "EX1 restore ingest failed" }
Write-Host "EX1: restored 5 件 + re-ingest OK (eval L2 aligned again)" -ForegroundColor Green

# --- EX2 · rag reject threshold --------------------------------------------
Write-Banner "025 EX2 rag_max_distance (probe + env)"
$marsD = Get-RagProbeDist $marsQ
$l2D = Get-RagProbeDist $l2Q
Write-Host "rag_probe mars top_distance=$marsD  L2 top_distance=$l2D"
if ($marsD -le $l2D) {
    Write-Host "WARN: mars distance not greater than L2; using SOVEREIGN_RAG_MAX_DISTANCE=0.35" -ForegroundColor Yellow
    $cap = 0.35
} else {
    $cap = [Math]::Round(($marsD + $l2D) / 2.0, 4)
}
$env:SOVEREIGN_RAG_MAX_DISTANCE = "$cap"
& (Join-Path $root "scripts\sovereign-health.ps1") | Out-Null
Write-Host "EX2: SOVEREIGN_RAG_MAX_DISTANCE=$cap (health should show rag_reject_enabled: true)"
& $py -m sovereign_ai.ask $marsQ
Invoke-PyEval "eval\qa.sample.jsonl"
Remove-Item Env:SOVEREIGN_RAG_MAX_DISTANCE -ErrorAction SilentlyContinue
Write-Host "EX2: cleared env; qa.sample 7/7 with temporary reject threshold" -ForegroundColor Green

# --- EX3 · SQL route + fan eval --------------------------------------------
Write-Banner "025 EX3 SQL / fan"
& $py -m sovereign_ai.ask "做一台 XF-120 材料费多少钱？"
Invoke-PyEval "eval\fan_qa.example.jsonl"
Write-Host "EX3: expect [route: sql] and 26.7 above; fan 6/6" -ForegroundColor Green

# --- EX4 · sql_nl_format demo + eval gate ----------------------------------
Write-Banner "025 EX4 sql_nl_format (ask only; eval forces template)"
$prevNl = $env:SOVEREIGN_SQL_NL_FORMAT
$env:SOVEREIGN_SQL_NL_FORMAT = "1"
& (Join-Path $root "scripts\sovereign-health.ps1") | Select-String "sql_nl_format"
& $py -m sovereign_ai.ask "做一台 XF-120 材料费多少钱？"
if ($prevNl) { $env:SOVEREIGN_SQL_NL_FORMAT = $prevNl } else { Remove-Item Env:SOVEREIGN_SQL_NL_FORMAT -ErrorAction SilentlyContinue }
& (Join-Path $root "scripts\eval-all.ps1")
if ($LASTEXITCODE -ne 0) { throw "EX4 eval-all failed" }
Write-Host "EX4: eval-all 13/13 with sql_nl_format off during eval" -ForegroundColor Green

# --- EX5 · probe with-doc + after-base (no LoRA train) -----------------------
Write-Banner "025 EX5 weight-rule probe phases A + B (no adapter training)"
if (-not (Test-Path $probeSrc)) { throw "Missing $probeSrc" }
Copy-Item -Force $probeSrc $probeRaw
& $py -m sovereign_ai.ingest | Out-Null
if ($LASTEXITCODE -ne 0) { throw "EX5 ingest probe md failed" }
Invoke-PyEval "eval\p1_weight_rule_probe.with_doc.example.jsonl"
Remove-Item -Force $probeRaw
& $py -m sovereign_ai.ingest --prune | Out-Null
if ($LASTEXITCODE -ne 0) { throw "EX5 prune failed" }
Invoke-PyEval "eval\p1_weight_rule_probe.after_doc_removed.base.example.jsonl"
Write-Host "EX5: phase C (adapter) skipped — train LoRA locally then run p1-weight-rule-probe.ps1 -Phase after-adapter" -ForegroundColor Yellow

# --- Final baseline ---------------------------------------------------------
if (-not $SkipFinalBaseline) {
    Write-Banner "P1 baseline (post walkthrough)"
    & (Join-Path $root "scripts\deploy-verify-p1-baseline.ps1")
}

Write-Host "`n025 Deploy walkthrough FINISHED." -ForegroundColor Green
Write-Host "Archive log to docs/journal/025-deploy-walkthrough-transcript.md (snippet)." -ForegroundColor Green
exit 0