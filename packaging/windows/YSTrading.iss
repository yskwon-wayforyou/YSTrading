; Inno Setup 6 — packages PyInstaller onedir output into a Windows installer.
; Prereq: run from repo root after `python scripts/build_desktop_bundle.py` (Windows),
;         so `dist\YSTrading\` exists.
; Build: "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging\windows\YSTrading.iss

#define MyAppName "YSTrading"
#define MyAppVersion "0.1.12"
#define MyAppPublisher "YSTrading"
#define MyAppExeName "YSTrading.exe"

[Setup]
AppId={{B8C4D3E2-5F6A-7890-BCDE-F12345678901}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\..\dist\export
OutputBaseFilename=YSTrading-Windows-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\..\dist\YSTrading\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
