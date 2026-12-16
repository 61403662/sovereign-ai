# Create Ollama tag from local GGUF + Qwen2.5 ChatML template (single FROM — no base blob).
#
# Prereq: verify-merged-p1-zt-probe PASS; GGUF from p1-zt-gguf-export (fix-merged + convert).
# Prefer F16 first (Q4 can garble small SFT); quantize after probe PASS.
#
#   .\scripts\ollama-create-p1zt-from-gguf.example.ps1
#   .\scripts\ollama-create-p1zt-from-gguf.example.ps1 -GgufFile p1-zt-q4_K_M.gguf

param(
    [string]$GgufFile = "",
    [string]$Tag = "qwen2.5:7b-instruct-p1-zt",
    [string]$BaseTemplateTag = "qwen2.5:7b-instruct-q4_K_M"
)

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$GgufDir = Join-Path $Repo "storage\gguf"
$Mf = Join-Path $GgufDir "Modelfile-gguf-p1zt.txt"

if (-not $GgufFile) {
    $f16 = Join-Path $GgufDir "p1-zt-f16.gguf"
    $q4 = Join-Path $GgufDir "p1-zt-q4_K_M.gguf"
    if (Test-Path $f16) { $GgufFile = "p1-zt-f16.gguf" }
    elseif (Test-Path $q4) { $GgufFile = "p1-zt-q4_K_M.gguf" }
    else { throw "No p1-zt-f16.gguf or p1-zt-q4_K_M.gguf under $GgufDir" }
}
if (-not (Test-Path (Join-Path $GgufDir $GgufFile))) {
    throw "Missing $(Join-Path $GgufDir $GgufFile)"
}

$raw = & ollama show $BaseTemplateTag --modelfile 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "ollama show $BaseTemplateTag failed — pull base model first."
}

$lines = New-Object System.Collections.Generic.List[string]
[void]$lines.Add("FROM ./$GgufFile")
[void]$lines.Add("")
foreach ($line in ($raw -split "`r?`n")) {
    if ($line -match '^\s*FROM\s') { continue }
    if ($line -match '^\s*ADAPTER\s') { continue }
    [void]$lines.Add($line)
}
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

$utf8 = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllLines($Mf, $lines, $utf8)
Write-Host "Wrote $Mf (FROM ./$GgufFile only)"
Select-String -Path $Mf -Pattern '^\s*FROM\s' | ForEach-Object { $_.Line }

$list = ollama list 2>&1 | Out-String
if ($list -match [regex]::Escape($Tag)) {
    Write-Host "Removing $Tag ..."
    ollama rm $Tag
    if ($LASTEXITCODE -ne 0) { throw "ollama rm failed" }
}

Push-Location $GgufDir
try {
    Write-Host "ollama create $Tag ..."
    ollama create $Tag -f (Split-Path -Leaf $Mf)
    if ($LASTEXITCODE -ne 0) { throw "ollama create failed" }
} finally {
    Pop-Location
}

& (Join-Path $PSScriptRoot "ollama-probe-p1-zt.example.ps1") -Model $Tag
exit $LASTEXITCODE