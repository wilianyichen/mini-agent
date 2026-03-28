#!/usr/bin/env python3
"""
Mini Agent 安装程序
创建Windows安装包
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def create_installer():
    """创建Windows安装程序"""
    print("=" * 60)
    print("🚀 Mini Agent 安装程序生成器")
    print("=" * 60)
    
    # 检查PyInstaller
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        print("📦 正在安装 PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller 安装完成")
    
    # 创建临时打包目录
    build_dir = Path("build")
    dist_dir = Path("dist")
    
    # 清理旧文件
    if build_dir.exists():
        shutil.rmtree(build_dir)
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    
    # 创建入口脚本
    entry_script = Path("mini_agent_launcher.py")
    entry_script.write_text('''
#!/usr/bin/env python3
import sys
import os
from pathlib import Path

# 确保工作目录正确
if getattr(sys, 'frozen', False):
    # 运行在打包环境中
    bundle_dir = Path(sys._MEIPASS)
    os.chdir(bundle_dir)
else:
    bundle_dir = Path(__file__).parent

# 添加路径
sys.path.insert(0, str(bundle_dir))

# 导入并运行
from main import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main())
''')
    
    # 创建安装配置
    spec_content = f'''
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['mini_agent_launcher.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('core', 'core'),
        ('skills', 'skills'),
        ('agent.json.example', '.'),
        ('README.md', '.'),
        ('QUICK_START.md', '.'),
    ],
    hiddenimports=['aiohttp', 'core.skill_system', 'core.llm_client', 'core.agent'],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MiniAgent',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='NONE',
)
'''
    
    spec_file = Path("mini_agent.spec")
    spec_file.write_text(spec_content)
    
    print("\n📦 正在打包...")
    
    # 运行PyInstaller
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "mini_agent.spec", "--clean"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"❌ 打包失败:\n{result.stderr}")
        return False
    
    print("✅ 打包完成")
    
    # 创建安装目录结构
    installer_dir = Path("MiniAgent_Installer")
    if installer_dir.exists():
        shutil.rmtree(installer_dir)
    
    installer_dir.mkdir()
    
    # 复制文件
    dist_exe = dist_dir / "MiniAgent.exe"
    if dist_exe.exists():
        shutil.copy(dist_exe, installer_dir / "MiniAgent.exe")
    
    # 创建安装脚本
    install_script = installer_dir / "install.bat"
    install_script.write_text('''@echo off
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
copy "MiniAgent.exe" "%INSTALL_DIR%\" >nul
copy "setup_config.exe" "%INSTALL_DIR%\" >nul 2>nul

:: 复制示例配置
if not exist "%INSTALL_DIR%\agent.json" (
    copy "agent.json.example" "%INSTALL_DIR%\agent.json" >nul 2>nul
)

:: 复制技能
xcopy /E /I /Y "skills" "%INSTALL_DIR%\skills" >nul 2>nul

:: 创建快捷方式
echo 创建快捷方式...
(
echo Set WshShell = CreateObject^("WScript.Shell"^)
echo strDesktop = WshShell.SpecialFolders^("Desktop"^)
echo Set oShellLink = WshShell.CreateShortcut^(strDesktop ^& "\\Mini Agent.lnk"^)
echo oShellLink.TargetPath = "%INSTALL_DIR%\\MiniAgent.exe"
echo oShellLink.WorkingDirectory = "%INSTALL_DIR%"
echo oShellLink.IconLocation = "%INSTALL_DIR%\\MiniAgent.exe,0"
echo oShellLink.Description = "Mini Agent - 极简AI助手"
echo oShellLink.Save
) > "%TEMP%\\CreateShortcut.vbs"

cscript //nologo "%TEMP%\\CreateShortcut.vbs"
del "%TEMP%\\CreateShortcut.vbs"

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
echo   2. 运行: %INSTALL_DIR%\\MiniAgent.exe
echo.
echo 首次使用请先配置:
echo   MiniAgent.exe --config
echo.
pause
''')
    
    # 创建配置向导程序
    config_script = installer_dir / "setup_config.py"
    config_script.write_text('''
#!/usr/bin/env python3
import json
import sys
from pathlib import Path

def main():
    print("=" * 60)
    print("🤖 Mini Agent 配置向导")
    print("=" * 60)
    
    config = {
        "id": "mini-agent",
        "name": "Mini Agent",
        "description": "我的极简Agent",
        "workspace_dir": "./workspace",
        "llm": {},
        "memory": {
            "dialog_level": {"enabled": True, "max_messages": 20},
            "session_level": {"enabled": True, "file": "memory/session_buffer.md"},
            "long_term": {"enabled": True, "storage": "memory/long_term/"}
        },
        "skills": {
            "auto_load": True,
            "skills_dir": "./skills",
            "enabled_skills": ["*"]
        },
        "system_prompt": "你是一个极简Agent助手。"
    }
    
    print("\\n选择LLM Provider:")
    print("1. OpenAI")
    print("2. DeepSeek")
    print("3. 硅基流动")
    print("4. 自定义")
    
    choice = input("\\n选择 (1-4): ").strip()
    
    providers = {
        "1": ("openai", "https://api.openai.com/v1", "gpt-4o-mini"),
        "2": ("openai", "https://api.deepseek.com/v1", "deepseek-chat"),
        "3": ("openai", "https://api.siliconflow.cn/v1", "Qwen/Qwen2.5-7B-Instruct"),
    }
    
    if choice in providers:
        p = providers[choice]
        config["llm"] = {
            "provider": p[0],
            "base_url": p[1],
            "api_key": input("API Key: ").strip(),
            "model": input(f"模型 (默认: {p[2]}): ").strip() or p[2],
            "alias": "default"
        }
    else:
        config["llm"] = {
            "provider": "openai",
            "base_url": input("API Base URL: ").strip(),
            "api_key": input("API Key: ").strip(),
            "model": input("模型名称: ").strip(),
            "alias": "custom"
        }
    
    with open("agent.json", 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print("\\n✅ 配置已保存！")
    print("现在可以运行 MiniAgent.exe")
    input("\\n按回车键退出...")

if __name__ == "__main__":
    main()
''')
    
    # 创建启动器
    print("\n📦 创建配置向导...")
    subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--name", "setup_config",
        str(config_script)
    ], capture_output=True)
    
    if (dist_dir / "setup_config.exe").exists():
        shutil.copy(dist_dir / "setup_config.exe", installer_dir / "setup_config.exe")
    
    # 复制示例配置和技能
    if Path("agent.json.example").exists():
        shutil.copy("agent.json.example", installer_dir / "agent.json.example")
    
    if Path("skills").exists():
        shutil.copytree("skills", installer_dir / "skills", dirs_exist_ok=True)
    
    # 创建README
    (installer_dir / "README.txt").write_text('''
Mini Agent 安装包
==================

使用方法:
1. 运行 install.bat 安装程序
2. 安装完成后运行 MiniAgent.exe --config 进行配置
3. 然后运行 MiniAgent.exe 启动Agent

文件说明:
- MiniAgent.exe      : 主程序
- setup_config.exe   : 配置向导
- install.bat        : 安装脚本
- skills/            : 技能目录
- agent.json.example : 配置示例

支持:
- GitHub: https://github.com/yourname/mini-agent
- 文档: 查看 QUICK_START.md
''')
    
    # 清理临时文件
    entry_script.unlink(missing_ok=True)
    spec_file.unlink(missing_ok=True)
    
    print("\n" + "=" * 60)
    print("✅ 安装包已创建: MiniAgent_Installer/")
    print("=" * 60)
    print("\n包含文件:")
    for f in installer_dir.iterdir():
        print(f"  - {f.name}")
    
    print("\n分发步骤:")
    print("1. 将 MiniAgent_Installer 文件夹打包为 zip")
    print("2. 或者使用 Inno Setup 创建正式安装程序")
    print("   下载: https://jrsoftware.org/isdl.php")
    print("\n用户安装:")
    print("  解压后运行 install.bat")
    
    return True


def create_inno_setup_script():
    """创建Inno Setup脚本"""
    script = '''
; Mini Agent 安装程序脚本

[Setup]
AppName=Mini Agent
AppVersion=1.0.0
DefaultDirName={{autopf}}\\MiniAgent
DefaultGroupName=Mini Agent
OutputDir=.
OutputBaseFilename=MiniAgent_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "MiniAgent_Installer\\MiniAgent.exe"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\\setup_config.exe"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\\agent.json.example"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\\skills\\*"; DestDir: "{{app}}\\skills"; Flags: ignoreversion recursesubdirs

[Dirs]
Name: "{{app}}\\workspace"
Name: "{{app}}\\memory"

[Icons]
Name: "{{group}}\\Mini Agent"; Filename: "{{app}}\\MiniAgent.exe"
Name: "{{group}}\\配置向导"; Filename: "{{app}}\\setup_config.exe"
Name: "{{autodesktop}}\\Mini Agent"; Filename: "{{app}}\\MiniAgent.exe"

[Run]
Filename: "{{app}}\\setup_config.exe"; Description: "立即配置"; Flags: postinstall skipifsilent
Filename: "{{app}}\\MiniAgent.exe"; Description: "启动 Mini Agent"; Flags: postinstall skipifsilent unchecked

[Code]
procedure InitializeWizard();
begin
  WizardForm.Caption := 'Mini Agent 安装向导';
end;
'''
    
    Path("mini_agent_setup.iss").write_text(script)
    print("\n📝 Inno Setup脚本已创建: mini_agent_setup.iss")
    print("使用 Inno Setup 编译此脚本创建正式安装程序")


if __name__ == "__main__":
    if create_installer():
        create_inno_setup_script()
