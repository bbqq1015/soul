@echo off
chcp 65001 >nul
REM 上杉绘梨衣 - 一键启动
REM 先杀旧进程 → 启 Bridge → 等 5s → 启 Bot + Watchdog
REM 叉掉对应窗口即停止对应服务，或运行 stop_all.bat 全部停止

set BASE=%~dp0
set VENV=%BASE%工具与部署\mem0-venv\Scripts\python.exe
set BRIDGE_DIR=%BASE%工具与部署\mem0-bridge
set BOT_DIR=%BASE%工具与部署\Telegram

echo ===================================
echo   上杉绘梨衣 - 启动服务
echo ===================================
echo.

REM 先停掉旧进程
echo 停止旧进程...
taskkill /f /im python.exe >nul 2>&1
timeout /t 2 >nul

REM 启动 Bridge
echo 启动 Mem0 Bridge...
start "Mem0 Bridge" cmd /k "chcp 65001 >nul && cd /d "%BRIDGE_DIR%" && set HF_ENDPOINT=https://hf-mirror.com && "%VENV%" mem0_bridge.py"
timeout /t 5 >nul
echo   Bridge 窗口已打开（叉掉即停）

echo.
echo 启动 Telegram Bot...
start "Telegram Bot" cmd /k "chcp 65001 >nul && cd /d "%BOT_DIR%" && set HF_ENDPOINT=https://hf-mirror.com && "%VENV%" telegram_bot.py"
echo   Bot 窗口已打开（叉掉即停）

echo.
echo ===================================
echo  已启动！两个窗口不要关。
echo  要停止时：叉掉窗口，或运行 stop_all.bat
echo ===================================
echo.
pause
