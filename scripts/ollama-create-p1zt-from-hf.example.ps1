# Import merged HF weights via Ollama (skips hand-rolled llama.cpp GGUF when that path misbehaves).
# Prereq: verify-merged-p1-zt-probe.example.py PASS on p1-zt-merged.
#
#   cd E:\sovereign-ai-repo
#   .\scripts\ollama-create-p1zt-from-hf.example.ps1
#
# This may take a while and needs free disk under Ollama's models dir.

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

# Ollama accepts HF folder; use forward slashes in FROM.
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
Write-Host "Creating $Tag (long run; Ollama converts safetensors)..."
ollama rm $Tag 2>$null
Push-Location $GgufDir
try {
    ollama create $Tag -f Modelfile-from-hf.txt
} finally {
    Pop-Location
}
Write-Host "Probe:"
& (Join-Path $PSScriptRoot "ollama-probe-p1-zt.example.ps1") -Model $Tag