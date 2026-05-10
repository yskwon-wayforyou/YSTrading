; Inno Setup 6 — packages PyInstaller onedir output into a Windows installer.
; Prereq: run from repo root after `python scripts/build_desktop_bundle.py` (Windows),
;         so `dist\AutoStockTrader\` exists.
; Build: "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging\windows\AutoStockTrader.iss

#define MyAppName "Auto Stock Trader"
#define MyAppVersion "0.1.2"
#define MyAppPublisher "auto_stock_trading"
#define MyAppExeName "AutoStockTrader.exe"

[Setup]
AppId={{A7B3C2D1-4E5F-6789-ABCD-EF0123456789}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\..\dist\export
OutputBaseFilename=AutoStockTrader-Windows-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\..\dist\AutoStockTrader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
