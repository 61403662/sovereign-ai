# Ollama tag from local Q4 GGUF + stop tokens only (no ollama show TEMPLATE layers).
#
#   cd E:\sovereign-ai-repo
#   .\scripts\ollama-create-p1zt-minimal-gguf.example.ps1

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$GgufDir = Join-Path $Repo "storage\gguf"
$Tag = "qwen2.5:7b-instruct-q4_K_M-p1-zt"
$Src = Join-Path $PSScriptRoot "Modelfile-p1zt-minimal.example.txt"
$Dst = Join-Path $GgufDir "Modelfile-minimal.txt"

if (-not (Test-Path (Join-Path $GgufDir "p1-zt-q4_K_M.gguf"))) {
    Write-Error "Missing p1-zt-q4_K_M.gguf under $GgufDir"
}
Copy-Item -Force $Src $Dst
Push-Location $GgufDir
try {
    ollama rm $Tag 2>$null
    ollama create $Tag -f Modelfile-minimal.txt
} finally {
    Pop-Location
}
& (Join-Path $PSScriptRoot "ollama-probe-p1-zt.example.ps1") -Model $Tag