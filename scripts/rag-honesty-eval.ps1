Set-Location $PSScriptRoot\..
if (-not $env:SOVEREIGN_RAG_MAX_DISTANCE) { $env:SOVEREIGN_RAG_MAX_DISTANCE = '0.38' }
& .\.venv\Scripts\python.exe -m sovereign_ai.eval eval\rag_honesty.example.jsonl
exit $LASTEXITCODE