# P1 weight-rule probe — run staged eval JSONL (not part of eval-all gate).
param(
    [ValidateSet("with-doc", "after-base", "after-adapter", "all")]
    [string] $Phase = "all"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root
$Py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { throw "Missing $Py — create .venv first." }

$AdapterCases = "eval\p1_weight_rule_probe.after_doc_removed.adapter.example.jsonl"
$Map = @{
    "with-doc"       = @("eval\p1_weight_rule_probe.with_doc.example.jsonl")
    "after-base"     = @("eval\p1_weight_rule_probe.after_doc_removed.base.example.jsonl")
    "after-adapter"  = @($AdapterCases)
    "all"            = @(
        "eval\p1_weight_rule_probe.with_doc.example.jsonl",
        "eval\p1_weight_rule_probe.after_doc_removed.base.example.jsonl",
        $AdapterCases
    )
}

foreach ($rel in $Map[$Phase]) {
    Write-Host "`n=== $rel ===" -ForegroundColor Cyan
    $evalArgs = @($rel)
    if ($rel -eq $AdapterCases) { $evalArgs += "--model-only" }
    & $Py -m sovereign_ai.eval @evalArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
Write-Host "`nP1 weight-rule probe ($Phase) finished." -ForegroundColor Green