@echo off
chcp 65001 >nul
REM 上杉绘梨衣 - 启动 Telegram Bot
REM 双击启动，叉掉窗口即停止
cd /d "%~dp0"
set HF_ENDPOINT=https://hf-mirror.com
echo Telegram Bot 启动中...
..\mem0-venv\Scripts\python.exe telegram_bot.py
pause
