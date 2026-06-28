@echo off
chcp 65001 >nul
REM HuggingFace mirror (hf-mirror.com)
set HF_ENDPOINT=https://hf-mirror.com
echo ===================================
echo  Erii - Start All
echo ===================================
echo.

cd /d "%~dp0mem0-bridge"

echo [Clean] Stopping old processes...
taskkill /f /im python.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo [1/3] Mem0 Bridge...
start "Bridge" /min ..\mem0-venv\Scripts\python.exe mem0_bridge.py
timeout /t 5 /nobreak >nul

powershell -Command "try { $r = Invoke-RestMethod 'http://127.0.0.1:8800/health' -TimeoutSec 3; Write-Host '      Bridge OK' } catch { Write-Host '      Bridge FAILED' }"

echo [2/3] Telegram Bot (via watchdog)...
cd /d "%~dp0Telegram"
start "Watchdog" /min ..\mem0-venv\Scripts\python.exe watchdog.py
timeout /t 5 /nobreak >nul

echo [3/3] Done. Watchdog keeps bot alive.
echo.
pause
