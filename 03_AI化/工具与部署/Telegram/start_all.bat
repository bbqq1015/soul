@echo off
echo ==============================
echo  Erii Services Launcher
echo ==============================
echo.

cd /d "%~dp0"

REM 1. Start Mem0 Bridge
echo [1/2] Starting Mem0 Bridge...
curl -s http://127.0.0.1:8800/health >nul 2>&1
if %errorlevel% equ 0 (
    echo       Bridge already running on port 8800
) else (
    start "Erii Bridge" /min cmd /c "cd /d ..\mem0-bridge && ..\mem0-venv\Scripts\python.exe mem0_bridge.py"
    echo       Bridge starting...
    timeout /t 4 /nobreak >nul
    curl -s http://127.0.0.1:8800/health >nul 2>&1
    if %errorlevel% equ 0 (
        echo       Bridge OK
    ) else (
        echo       Bridge failed! Check mem0-bridge\mem0_bridge.py
    )
)

echo.

REM 2. Start Telegram Bot
echo [2/2] Starting Telegram Bot...
..\mem0-venv\Scripts\python.exe telegram_bot.py

pause
