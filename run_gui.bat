@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在启动 Mini Agent GUI...
python gui.py
if errorlevel 1 (
    echo 启动失败，请检查Python环境
    pause
)
