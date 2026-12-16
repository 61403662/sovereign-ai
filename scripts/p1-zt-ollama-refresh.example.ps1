# Convert the verified HF merge as-is, preserving Qwen2.5-7B's output head.
# Run after verify-merged-p1-zt-probe.example.py passes.

param(
    [string]$LlamaConvert = "E:\llama.cpp\convert_hf_to_gguf.py"
)

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VenvPy = Join-Path $Repo ".venv-train\Scripts\python.exe"
$Merged = Join-Path $Repo "storage\hf-merged\p1-zt-merged"
$GgufDir = Join-Path $Repo "storage\gguf"
$F16Name = "p1-zt-f16-intact.gguf"
$F16 = Join-Path $GgufDir $F16Name
$Tag = "qwen2.5:7b-instruct-p1-zt-intact"

if (-not (Test-Path -LiteralPath $VenvPy -PathType Leaf)) { throw "Missing $VenvPy" }
if (-not (Test-Path -LiteralPath $LlamaConvert -PathType Leaf)) {
    throw "Missing converter: $LlamaConvert"
}
$config = Get-Content -LiteralPath (Join-Path $Merged "config.json") -Raw -Encoding UTF8 | ConvertFrom-Json
if ($config.model_type -ne "qwen2" -or $config.tie_word_embeddings -isnot [bool] -or
    $config.tie_word_embeddings) {
    throw "Expected the verified Qwen2.5-7B merge with tie_word_embeddings=false. Do not use the stripped export."
}

[void](New-Item -ItemType Directory -Force -Path $GgufDir)
$Partial = Join-Path $GgufDir ("p1-zt-" + [guid]::NewGuid().ToString("N") + ".gguf")
try {
    Write-Host "Converting F16 from $Merged ..."
    & $VenvPy $LlamaConvert $Merged --outfile $Partial --outtype f16
    if ($LASTEXITCODE -ne 0) { throw "convert_hf_to_gguf failed with exit $LASTEXITCODE" }
    Move-Item -LiteralPath $Partial -Destination $F16 -Force
} finally {
    if (Test-Path -LiteralPath $Partial -PathType Leaf) {
        Remove-Item -LiteralPath $Partial
    }
}

& (Join-Path $PSScriptRoot "ollama-create-p1zt-from-gguf.example.ps1") -GgufFile $F16Name -Tag $Tag
exit $LASTEXITCODE