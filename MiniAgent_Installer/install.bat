@echo off
chcp 65001 >nul
echo ================================================
echo 🤖 Mini Agent 安装程序
echo ================================================
echo.

set "INSTALL_DIR=%USERPROFILE%\MiniAgent"

:: 选择安装路径
echo 默认安装路径: %INSTALL_DIR%
set /p "CUSTOM_DIR=输入新路径(直接回车使用默认): "

if not "!CUSTOM_DIR!"=="" (
    set "INSTALL_DIR=!CUSTOM_DIR!"
)

echo.
echo 安装到: %INSTALL_DIR%
pause

:: 创建目录
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
if not exist "%INSTALL_DIR%\workspace" mkdir "%INSTALL_DIR%\workspace"
if not exist "%INSTALL_DIR%\memory" mkdir "%INSTALL_DIR%\memory"
if not exist "%INSTALL_DIR%\skills" mkdir "%INSTALL_DIR%\skills"

:: 复制文件
copy "MiniAgent.exe" "%INSTALL_DIR%" >nul
copy "setup_config.exe" "%INSTALL_DIR%" >nul 2>nul

:: 复制示例配置
if not exist "%INSTALL_DIR%gent.json" (
    copy "agent.json.example" "%INSTALL_DIR%gent.json" >nul 2>nul
)

:: 复制技能
xcopy /E /I /Y "skills" "%INSTALL_DIR%\skills" >nul 2>nul

:: 创建快捷方式
echo 创建快捷方式...
(
echo Set WshShell = CreateObject^("WScript.Shell"^)
echo strDesktop = WshShell.SpecialFolders^("Desktop"^)
echo Set oShellLink = WshShell.CreateShortcut^(strDesktop ^& "\Mini Agent.lnk"^)
echo oShellLink.TargetPath = "%INSTALL_DIR%\MiniAgent.exe"
echo oShellLink.WorkingDirectory = "%INSTALL_DIR%"
echo oShellLink.IconLocation = "%INSTALL_DIR%\MiniAgent.exe,0"
echo oShellLink.Description = "Mini Agent - 极简AI助手"
echo oShellLink.Save
) > "%TEMP%\CreateShortcut.vbs"

cscript //nologo "%TEMP%\CreateShortcut.vbs"
del "%TEMP%\CreateShortcut.vbs"

echo.
echo ================================================
echo ✅ 安装完成！
echo ================================================
echo.
echo 安装路径: %INSTALL_DIR%
echo 桌面快捷方式已创建
echo.
echo 启动方式:
echo   1. 双击桌面上的 "Mini Agent"
echo   2. 运行: %INSTALL_DIR%\MiniAgent.exe
echo.
echo 首次使用请先配置:
echo   MiniAgent.exe --config
echo.
pause
