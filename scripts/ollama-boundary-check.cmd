@echo off
setlocal
cd /d %~dp0..
.\.venv\Scripts\python.exe -m sovereign_ai.ollama_boundary
exit /b %ERRORLEVEL%