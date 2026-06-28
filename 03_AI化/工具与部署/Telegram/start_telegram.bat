@echo off
cd /d "%~dp0"
REM HuggingFace mirror (hf-mirror.com)
set HF_ENDPOINT=https://hf-mirror.com
echo Starting Erii Telegram Bot...
..\mem0-venv\Scripts\python.exe telegram_bot.py
pause
