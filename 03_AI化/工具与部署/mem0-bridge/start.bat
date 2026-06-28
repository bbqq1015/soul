@echo off
cd /d "%~dp0"
REM HuggingFace mirror (hf-mirror.com)
set HF_ENDPOINT=https://hf-mirror.com

REM Check if already running
curl -s http://127.0.0.1:8800/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Mem0 Bridge is already running on port 8800
    curl -s http://127.0.0.1:8800/health
    echo.
    pause
    exit /b 0
)

echo Starting Mem0 Bridge v3.0...
..\mem0-venv\Scripts\python.exe mem0_bridge.py
pause
