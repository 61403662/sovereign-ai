@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0auto-compound-eval.ps1" %*