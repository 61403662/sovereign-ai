@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build-external-bom-demo.ps1" %*