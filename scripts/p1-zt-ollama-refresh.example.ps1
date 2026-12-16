# End-to-end: export -> fresh F16 GGUF -> Ollama tag -> probe.
# Run only after verify-merged-p1-zt-probe.example.py PASS.
#
#   cd E:\sovereign-ai-repo
#   .\scripts\p1-zt-ollama-refresh.example.ps1

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VenvPy = Join-Path $Repo ".venv-train\Scripts\python.exe"
$Export = Join-Path $Repo "storage\hf-merged\p1-zt-gguf-export"
$GgufDir = Join-Path $Repo "storage\gguf"
$F16 = Join-Path $GgufDir "p1-zt-f16.gguf"
$Tag = "qwen2.5:7b-instruct-p1-zt"
$LlamaConvert = "E:\llama.cpp\convert_hf_to_gguf.py"

if (-not (Test-Path $VenvPy)) { throw "Missing $VenvPy" }
if (-not (Test-Path (Join-Path $Export "config.json"))) {
    & $VenvPy (Join-Path $Repo "scripts\fix-merged-qwen-for-gguf.example.py")
}
if (-not (Test-Path $LlamaConvert)) {
    throw "Set LlamaConvert path: $LlamaConvert"
}

Write-Host "Removing stale GGUF (must match latest export)..." -ForegroundColor Yellow
Remove-Item -Force -ErrorAction SilentlyContinue $F16
Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $GgufDir "p1-zt-q4_K_M.gguf")

Write-Host "Converting F16 from $Export ..."
$env:USE_HUB_KERNELS = "false"
& $VenvPy $LlamaConvert $Export --outfile $F16 --outtype f16
if ($LASTEXITCODE -ne 0) { throw "convert_hf_to_gguf failed" }

$expTime = (Get-Item $Export\model.safetensors -ErrorAction Stop).LastWriteTime
$ggTime = (Get-Item $F16).LastWriteTime
Write-Host "export shard: $expTime  |  f16 gguf: $ggTime"

# A) minimal: rely on GGUF-embedded chat template + stops
$Minimal = Join-Path $GgufDir "Modelfile-minimal-fresh.txt"
$mfLines = Get-Content (Join-Path $Repo "scripts\Modelfile-p1zt-minimal.example.txt") -Encoding utf8
[System.IO.File]::WriteAllLines($Minimal, $mfLines, (New-Object System.Text.UTF8Encoding $false))

$list = ollama list 2>&1 | Out-String
if ($list -match [regex]::Escape($Tag)) {
    ollama rm $Tag | Out-Null
}
Push-Location $GgufDir
try {
    Write-Host "ollama create $Tag (minimal Modelfile) ..."
    ollama create $Tag -f (Split-Path -Leaf $Minimal)
    if ($LASTEXITCODE -ne 0) { throw "ollama create failed" }
} finally { Pop-Location }

& (Join-Path $Repo "scripts\ollama-probe-p1-zt.example.ps1") -Model $Tag
if ($LASTEXITCODE -eq 0) { exit 0 }

Write-Host "Minimal failed; retry with full ChatML template from base tag ..." -ForegroundColor Yellow
& (Join-Path $Repo "scripts\ollama-create-p1zt-from-gguf.example.ps1") -GgufFile "p1-zt-f16.gguf" -Tag $Tag
exit $LASTEXITCODE