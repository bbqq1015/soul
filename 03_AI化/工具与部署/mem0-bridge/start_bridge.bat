@echo off
chcp 65001 >nul
REM 上杉绘梨衣 - 启动 Mem0 Bridge（记忆服务）
REM 双击启动，叉掉窗口即停止
cd /d "%~dp0"
set HF_ENDPOINT=https://hf-mirror.com
echo Mem0 Bridge 启动中...
..\mem0-venv\Scripts\python.exe mem0_bridge.py
pause
