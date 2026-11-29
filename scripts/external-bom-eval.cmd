@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0external-bom-eval.ps1" %*