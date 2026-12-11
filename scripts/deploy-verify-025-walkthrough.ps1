# 025 专题 · Deploy 例 1～4 + 探针 A/B（自动复原 config/raw，末尾复跑 P1 baseline）
# Usage:  cd E:\sovereign-ai-repo; .\scripts\deploy-verify-025-walkthrough.ps1

param(
    [switch]$SkipFinalBaseline,
    [switch]$SkipEx5
)

$ErrorActionPreference = "Stop"
$root = if ($PSScriptRoot) { Resolve-Path (Join-Path $PSScriptRoot "..") } else { Get-Location }
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Missing $py" }
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

$rawMd = Join-Path $root "data\raw\incoming-inspection-sample.md"
$probeSrc = Join-Path $root "data\samples\p1-synthetic-train-rule.md"
$probeRaw = Join-Path $root "data\raw\p1-synthetic-train-rule.md"

$l2Q = "每批尺寸抽检至少几件？"
$marsQ = "火星上风机检验标准是什么？"

function Write-Banner($msg) {
    Write-Host "`n========== $msg ==========" -ForegroundColor Cyan
}

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($Path, $Text, $utf8)
}

function Invoke-PyEval($rel) {
    $full = Join-Path $root $rel
    if (-not (Test-Path $full)) { throw "missing eval file: $rel" }
    & $py -m sovereign_ai.eval $rel
    if ($LASTEXITCODE -ne 0) { throw "eval failed: $rel" }
}

function Invoke-Ask([string]$Question) {
    & $py -m sovereign_ai.ask $Question
    if ($LASTEXITCODE -ne 0) { throw "ask failed: $Question" }
}

function Get-RagProbeDist([string]$Question) {
    $code = 'import sys; from sovereign_ai.ask.runner import probe_rag_top_distance; d=probe_rag_top_distance(sys.argv[1]); v=d.get("top_distance"); print("" if v is None else v)'
    $dist = & $py -c $code $Question
    if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($dist)) {
        throw "rag_probe missing top_distance for: $Question (is Chroma up?)"
    }
    return [double]$dist.Trim()
}

function Set-SampleCountFive([string]$Text) {
    return ($Text -replace '(每批至少抽检\s*)6(\s*件)', '${1}5${2}')
}

function Set-SampleCountSix([string]$Text) {
    return ($Text -replace '(每批至少抽检\s*)5(\s*件)', '${1}6${2}')
}

# --- EX1 · stale + re-ingest -----------------------------------------------
Write-Banner "025 EX1 re-ingest (5 to 6, restore 5)"
$sampleMd = Join-Path $root "data\samples\incoming-inspection-sample.md"
if (-not (Test-Path $sampleMd)) { throw "Missing $sampleMd" }
Copy-Item -Force $sampleMd $rawMd
$ex1Backup = [System.IO.File]::ReadAllText($rawMd, [System.Text.UTF8Encoding]::new($false))
if ($ex1Backup -notmatch '每批至少抽检\s*5\s*件') {
    throw "EX1: sample md missing expected 5-piece line; fix data/samples/incoming-inspection-sample.md"
}
$ex1Edited = Set-SampleCountSix $ex1Backup
if ($ex1Edited -eq $ex1Backup) { throw "EX1: replace 5 to 6 failed" }
Write-Utf8NoBom $rawMd $ex1Edited
& (Join-Path $root "scripts\ingest-status.ps1")
Write-Host "EX1: expect stale_on_disk for incoming-inspection-sample.md above" -ForegroundColor Yellow
& $py -m sovereign_ai.ingest
if ($LASTEXITCODE -ne 0) { throw "EX1 ingest after edit failed" }
Invoke-Ask $l2Q
Write-Host "EX1: ask after re-ingest should mention 6 件" -ForegroundColor Yellow
Write-Utf8NoBom $rawMd $ex1Backup
& $py -m sovereign_ai.ingest
if ($LASTEXITCODE -ne 0) { throw "EX1 restore ingest failed" }
Write-Host "EX1: restored 5 件 + re-ingest OK (eval L2 aligned again)" -ForegroundColor Green

# --- EX2 · rag reject threshold --------------------------------------------
Write-Banner "025 EX2 rag_max_distance (probe + env)"
$marsD = Get-RagProbeDist $marsQ
$l2D = Get-RagProbeDist $l2Q
Write-Host "rag_probe mars top_distance=$marsD  L2 top_distance=$l2D"
if ($marsD -gt $l2D) {
    $cap = [Math]::Round($l2D + ($marsD - $l2D) * 0.5, 4)
} else {
    Write-Host "WARN: mars distance not greater than L2; using cap=0.35" -ForegroundColor Yellow
    $cap = 0.35
}
$env:SOVEREIGN_RAG_MAX_DISTANCE = "$cap"
& (Join-Path $root "scripts\sovereign-health.ps1")
Write-Host "EX2: SOVEREIGN_RAG_MAX_DISTANCE=$cap (expect rag_reject_enabled: true)"
Invoke-Ask $marsQ
try {
    Invoke-PyEval "eval\qa.sample.jsonl"
} catch {
    Remove-Item Env:SOVEREIGN_RAG_MAX_DISTANCE -ErrorAction SilentlyContinue
    throw "EX2: qa.sample failed with cap=$cap — try manually: rag_probe both questions, set cap between distances. $_"
}
Remove-Item Env:SOVEREIGN_RAG_MAX_DISTANCE -ErrorAction SilentlyContinue
Write-Host "EX2: cleared env; qa.sample 7/7 with temporary reject threshold" -ForegroundColor Green

# --- EX3 · SQL route + fan eval --------------------------------------------
Write-Banner "025 EX3 SQL / fan"
Invoke-Ask "做一台 XF-120 材料费多少钱？"
Invoke-PyEval "eval\fan_qa.example.jsonl"
Write-Host "EX3: expect [route: sql] and 26.7 above; fan 6/6" -ForegroundColor Green

# --- EX4 · sql_nl_format demo + eval gate ----------------------------------
Write-Banner "025 EX4 sql_nl_format (ask only; eval forces template)"
$prevNl = $env:SOVEREIGN_SQL_NL_FORMAT
$env:SOVEREIGN_SQL_NL_FORMAT = "1"
& (Join-Path $root "scripts\sovereign-health.ps1") | Select-String "sql_nl_format"
Invoke-Ask "做一台 XF-120 材料费多少钱？"
if ($prevNl) { $env:SOVEREIGN_SQL_NL_FORMAT = $prevNl } else { Remove-Item Env:SOVEREIGN_SQL_NL_FORMAT -ErrorAction SilentlyContinue }
& (Join-Path $root "scripts\eval-all.ps1")
if ($LASTEXITCODE -ne 0) { throw "EX4 eval-all failed" }
Write-Host "EX4: eval-all 13/13 with sql_nl_format off during eval" -ForegroundColor Green

# --- EX5 · probe with-doc + after-base (no LoRA train) -----------------------
if ($SkipEx5) {
    Write-Host "SKIP EX5 (-SkipEx5)" -ForegroundColor Yellow
} else {
    Write-Banner "025 EX5 weight-rule probe phases A + B (no adapter training)"
    if (-not (Test-Path $probeSrc)) { throw "Missing $probeSrc" }
    $probePy = Join-Path $root "scripts\verify_p1_probe_walkthrough.py"
    if (-not (Test-Path $probePy)) { throw "Missing verify_p1_probe_walkthrough.py — git pull" }
    try {
        Copy-Item -Force $probeSrc $probeRaw
        & $py -m sovereign_ai.ingest
        if ($LASTEXITCODE -ne 0) { throw "EX5 ingest probe md failed" }
        & $py $probePy --phase with-doc
        if ($LASTEXITCODE -ne 0) { throw "EX5 with-doc probe failed (RAG should cite p1-synthetic-train-rule.md and mention ZT-)" }
    } finally {
        if (Test-Path $probeRaw) { Remove-Item -Force -LiteralPath $probeRaw }
        & $py -m sovereign_ai.ingest --prune
        if ($LASTEXITCODE -ne 0) { throw "EX5 prune failed" }
    }
    & $py $probePy --phase after-base
    if ($LASTEXITCODE -ne 0) { throw "EX5 after-base probe failed (base must not answer ZT- without doc)" }
    Write-Host "EX5: phase C (adapter) skipped — train LoRA then p1-weight-rule-probe.ps1 -Phase after-adapter" -ForegroundColor Yellow
}

# --- Final baseline ---------------------------------------------------------
if (-not $SkipFinalBaseline) {
    Write-Banner "P1 baseline (post walkthrough)"
    & (Join-Path $root "scripts\deploy-verify-p1-baseline.ps1")
}

Write-Host "`n025 Deploy walkthrough FINISHED." -ForegroundColor Green
exit 0