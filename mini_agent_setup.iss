
; Mini Agent 安装程序脚本

[Setup]
AppName=Mini Agent
AppVersion=1.0.0
DefaultDirName={{autopf}}\MiniAgent
DefaultGroupName=Mini Agent
OutputDir=.
OutputBaseFilename=MiniAgent_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "MiniAgent_Installer\MiniAgent.exe"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\setup_config.exe"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\agent.json.example"; DestDir: "{{app}}"; Flags: ignoreversion
Source: "MiniAgent_Installer\skills\*"; DestDir: "{{app}}\skills"; Flags: ignoreversion recursesubdirs

[Dirs]
Name: "{{app}}\workspace"
Name: "{{app}}\memory"

[Icons]
Name: "{{group}}\Mini Agent"; Filename: "{{app}}\MiniAgent.exe"
Name: "{{group}}\配置向导"; Filename: "{{app}}\setup_config.exe"
Name: "{{autodesktop}}\Mini Agent"; Filename: "{{app}}\MiniAgent.exe"

[Run]
Filename: "{{app}}\setup_config.exe"; Description: "立即配置"; Flags: postinstall skipifsilent
Filename: "{{app}}\MiniAgent.exe"; Description: "启动 Mini Agent"; Flags: postinstall skipifsilent unchecked

[Code]
procedure InitializeWizard();
begin
  WizardForm.Caption := 'Mini Agent 安装向导';
end;
