# Ollama tag from local Q4 GGUF + stop tokens only (no ollama show TEMPLATE layers).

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
$list = ollama list 2>&1 | Out-String
if ($list -match [regex]::Escape($Tag)) {
    ollama rm $Tag
    if ($LASTEXITCODE -ne 0) { throw "ollama rm failed" }
}
Push-Location $GgufDir
try {
    ollama create $Tag -f Modelfile-minimal.txt
    if ($LASTEXITCODE -ne 0) { throw "ollama create failed" }
} finally {
    Pop-Location
}
& (Join-Path $PSScriptRoot "ollama-probe-p1-zt.example.ps1") -Model $Tag
exit $LASTEXITCODE