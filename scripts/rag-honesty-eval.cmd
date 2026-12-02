@echo off
setlocal
cd /d %~dp0..
if not defined SOVEREIGN_RAG_MAX_DISTANCE set SOVEREIGN_RAG_MAX_DISTANCE=0.38
.\.venv\Scripts\python.exe -m sovereign_ai.eval eval\rag_honesty.example.jsonl
exit /b %ERRORLEVEL%