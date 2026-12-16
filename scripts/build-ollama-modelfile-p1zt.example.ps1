# Build Modelfile-p1zt.txt: one GGUF weight + Qwen chat TEMPLATE from base tag.
# Run from repo root or storage\gguf on Deploy (Windows).
#
#   cd E:\sovereign-ai-repo\storage\gguf
#   .\..\..\scripts\build-ollama-modelfile-p1zt.example.ps1
#
# Success check after `ollama create`:
#   - log must NOT contain sha256-2bada8... (official qwen weights blob)
#   - only your GGUF layer (e.g. sha256-5847d07b...)

$ErrorActionPreference = "Stop"

$GgufName = "p1-zt-q4_K_M.gguf"
$BaseTag = "qwen2.5:7b-instruct-q4_K_M"
$OutName = "Modelfile-p1zt.txt"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ggufDir = Resolve-Path (Join-Path $here "..\storage\gguf")
$outPath = Join-Path $ggufDir $OutName
$ggufPath = Join-Path $ggufDir $GgufName

if (-not (Test-Path $ggufPath)) {
    Write-Error "Missing $ggufPath — convert/quantize the merged model first."
}

$raw = & ollama show $BaseTag --modelfile 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Error "ollama show $BaseTag failed. Is the base model pulled?"
}

$lines = New-Object System.Collections.Generic.List[string]
[void]$lines.Add("FROM ./$GgufName")
[void]$lines.Add("")

foreach ($line in ($raw -split "`r?`n")) {
    if ($line -match '^\s*FROM\s') { continue }
    if ($line -match '^\s*ADAPTER\s') { continue }
    [void]$lines.Add($line)
}

# Qwen2.5 ChatML: without stop tokens Ollama often never ends (garbage stream).
$body = ($lines -join "`n")
if ($body -notmatch 'PARAMETER\s+stop') {
    [void]$lines.Add("")
    [void]$lines.Add('PARAMETER stop "<|im_end|>"')
    [void]$lines.Add('PARAMETER stop <|endoftext|>')
}
if ($body -notmatch 'PARAMETER\s+num_predict') {
    [void]$lines.Add("PARAMETER num_predict 128")
}
if ($body -notmatch 'PARAMETER\s+temperature') {
    [void]$lines.Add("PARAMETER temperature 0")
}

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllLines($outPath, $lines, $utf8NoBom)

Write-Host "Wrote $outPath"
Write-Host ""
Write-Host "FROM lines (must be exactly one):"
Select-String -Path $outPath -Pattern '^\s*FROM\s' | ForEach-Object { $_.Line }