# Import merged HF weights via Ollama (skips hand-rolled llama.cpp GGUF when that path misbehaves).
# Prereq: verify-merged-p1-zt-probe.example.py PASS on p1-zt-merged.
#
#   cd E:\sovereign-ai-repo
#   .\scripts\ollama-create-p1zt-from-hf.example.ps1
#
# Exit 0 only if ollama create succeeds and probe contains ZT-.

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Merged = Join-Path $Repo "storage\hf-merged\p1-zt-merged"
$Tag = "qwen2.5:7b-instruct-p1-zt"
$GgufDir = Join-Path $Repo "storage\gguf"
$Mf = Join-Path $GgufDir "Modelfile-from-hf.txt"

if (-not (Test-Path (Join-Path $Merged "config.json"))) {
    Write-Error "Missing merged model: $Merged — run merge-p1-zt-lora.example.py first."
}
New-Item -ItemType Directory -Force -Path $GgufDir | Out-Null

$fromPath = ($Merged -replace '\\', '/')
$lines = @(
    "FROM $fromPath"
    ""
    'PARAMETER stop "<|im_end|>"'
    "PARAMETER stop <|endoftext|>"
    "PARAMETER temperature 0"
    "PARAMETER num_predict 128"
)
$utf8 = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllLines($Mf, $lines, $utf8)
Write-Host "Wrote $Mf"

$list = ollama list 2>&1 | Out-String
if ($list -match [regex]::Escape($Tag)) {
    Write-Host "Removing existing tag $Tag ..."
    ollama rm $Tag
    if ($LASTEXITCODE -ne 0) {
        throw "ollama rm $Tag failed with exit $LASTEXITCODE"
    }
} else {
    Write-Host "No existing tag $Tag (skip rm)."
}

Write-Host "Creating $Tag (long run; Ollama converts safetensors)..."
Push-Location $GgufDir
try {
    ollama create $Tag -f Modelfile-from-hf.txt
    if ($LASTEXITCODE -ne 0) {
        throw "ollama create failed with exit $LASTEXITCODE"
    }
} finally {
    Pop-Location
}

Write-Host "Probe:"
& (Join-Path $PSScriptRoot "ollama-probe-p1-zt.example.ps1") -Model $Tag
exit $LASTEXITCODE