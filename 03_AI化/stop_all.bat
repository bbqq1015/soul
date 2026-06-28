@echo off
chcp 65001 >nul
REM 上杉绘梨衣 - 停止所有服务
taskkill /f /im python.exe >nul 2>&1
echo 所有服务已停止。
pause
