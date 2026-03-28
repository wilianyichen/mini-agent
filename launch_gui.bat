@echo off
chcp 65001 >nul
title Mini Agent GUI
echo ==========================================
echo      Mini Agent 图形界面启动器
echo ==========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请确保Python已安装并添加到PATH
    pause
    exit /b 1
)

echo [✓] Python已找到
echo.

REM 检查依赖
echo 检查依赖...
python -c "import tkinter" 2>nul
if errorlevel 1 (
    echo [警告] tkinter未安装，正在尝试安装...
    pip install tk
)

python -c "from PIL import Image" 2>nul
if errorlevel 1 (
    echo [警告] Pillow未安装，正在安装...
    pip install Pillow
)

python -c "import aiohttp" 2>nul
if errorlevel 1 (
    echo [警告] aiohttp未安装，正在安装...
    pip install aiohttp
)

echo [✓] 依赖检查完成
echo.

REM 启动GUI
echo 启动 Mini Agent GUI...
echo.

python gui_main.py %*

if errorlevel 1 (
    echo.
    echo [错误] 程序异常退出
    pause
)
