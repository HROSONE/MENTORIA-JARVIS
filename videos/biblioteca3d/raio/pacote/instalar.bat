@echo off
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar.ps1" %*
set E=%errorlevel%
echo.
if "%~1"=="" pause
exit /b %E%
