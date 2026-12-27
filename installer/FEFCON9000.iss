; FEFCON9000 v0.1.0-alpha - Inno Setup 6 Full Suite Windows Installer (GUI + CLI / CLI Only / Custom)
; Author: Frank Forrester (http://frankforrester.com)
; GitHub: https://github.com/ciphersson
; FEF9:   https://github.com/ciphersson/FEF9

#define MyAppName "FEFCON9000"
#define MyAppVersion "0.1.0-alpha"
#define MyAppPublisher "Frank Forrester"
#define MyAppURL "http://frankforrester.com"
#define MyGitHubURL "https://github.com/ciphersson"
#define MyFEF9URL "https://github.com/ciphersson/FEF9"
#define MyAppExeName "FEFCON9000_GUI.exe"
#define MyCliExeName "fefcon9000.exe"

[Setup]
AppId={{8F9C9000-4E5F-4B1C-9A09-FEF9C0900001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} v{#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyGitHubURL}
AppUpdatesURL={#MyFEF9URL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=EULA_AND_LICENSE.txt
InfoAfterFile=INFO_AFTER.txt
SetupIconFile=..\assets\fefcon9000.ico
UninstallDisplayIcon={app}\{#MyCliExeName}
UninstallDisplayName={#MyAppName} v{#MyAppVersion}
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
OutputDir=output
OutputBaseFilename=FEFCON9000_Setup_v{#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Types]
Name: "full"; Description: "Full Suite (GUI + CLI alongside each other)"
Name: "clionly"; Description: "CLI Only (Standalone command-line & MCP server)"
Name: "custom"; Description: "Custom installation"; Flags: iscustom

[Components]
Name: "cli"; Description: "FEFCON9000 CLI & AI MCP Server (fefcon9000.exe)"; Types: full clionly custom; Flags: fixed
Name: "gui"; Description: "FEFCON9000 Desktop GUI Launcher (FEFCON9000_GUI.exe)"; Types: full custom

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Components: gui
Name: "addtopath"; Description: "Add fefcon9000.exe CLI to your User PATH"; GroupDescription: "System Integration:"; Components: cli
Name: "contextmenu"; Description: "Add Windows Explorer right-click menu (Compress with FEFcon / Extract / Open GUI)"; GroupDescription: "System Integration:"
Name: "fileassoc"; Description: "Associate .feff, .fefAI, .fefM, .fefV, .fefI, .fefD, .fefX, .fefdict with FEFCON9000 (Green/Black Icon)"; GroupDescription: "File Associations:"
Name: "fileassoc_compat"; Description: "Also associate .zip and .gz archives with FEFCON9000 (Green/Black Icon)"; GroupDescription: "File Associations:"; Flags: unchecked

[Files]
Source: "..\fefcon9000.exe"; DestDir: "{app}"; Flags: ignoreversion; Components: cli
Source: "..\FEFCON9000_GUI.exe"; DestDir: "{app}"; Flags: ignoreversion; Components: gui
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "EULA_AND_LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\fefcon9000.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "..\assets\fefcon9000_file.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "..\docs\FEFCON9000_Technical_Report.pdf"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\scripts\install_context_menu.ps1"; DestDir: "{app}\scripts"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName} GUI"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\assets\fefcon9000.ico"; Components: gui
Name: "{group}\{#MyAppName} CLI Help"; Filename: "{app}\{#MyCliExeName}"; Parameters: "help"; IconFilename: "{app}\assets\fefcon9000.ico"; Components: cli
Name: "{group}\{#MyAppName} Technical Report (PDF)"; Filename: "{app}\docs\FEFCON9000_Technical_Report.pdf"
Name: "{group}\{#MyAppName} Website (frankforrester.com)"; Filename: "{#MyAppURL}"
Name: "{group}\ciphersson on GitHub"; Filename: "{#MyGitHubURL}"
Name: "{group}\FEF9 Language on GitHub"; Filename: "{#MyFEF9URL}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\assets\fefcon9000.ico"; Tasks: desktopicon; Components: gui

[Registry]
; Optional HKCU Windows Explorer right-click menu ("Compress with FEFcon")
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFF"; ValueType: string; ValueData: "Compress with FEFcon"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFF"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFF\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" a ""%1.feff"" ""%1"""; Tasks: contextmenu

Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFAI"; ValueType: string; ValueData: "Compress with FEFcon (.fefAI Mode)"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFAI"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_FEFAI\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" a -mx=7 ""%1.fefAI"" ""%1"""; Tasks: contextmenu

Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_FEFF"; ValueType: string; ValueData: "Compress with FEFcon"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_FEFF"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_FEFF\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" a -ms=on ""%1.feff"" ""%1"""; Tasks: contextmenu

Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_GUI"; ValueType: string; ValueData: "Open in FEFCON9000 GUI"; Flags: uninsdeletekey; Tasks: contextmenu; Components: gui
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_GUI"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu; Components: gui
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_GUI\command"; ValueType: string; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: contextmenu; Components: gui

; Native FEFCON9000 Archive Type (green-on-black document icon!)
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive"; ValueType: string; ValueData: "FEFCON9000 Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive\DefaultIcon"; ValueType: string; ValueData: "{app}\assets\fefcon9000_file.ico"; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive\shell\open"; ValueType: string; ValueData: "Open in FEFCON9000"; Tasks: fileassoc; Components: gui
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive\shell\open\command"; ValueType: string; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: fileassoc; Components: gui
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive\shell\extract"; ValueType: string; ValueData: "Extract with FEFcon"; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.Archive\shell\extract\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" x ""%1"" ""-o%1_extracted"""; Tasks: fileassoc

Root: HKCU; Subkey: "Software\Classes\.feff"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefAI"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefM"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefV"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefI"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefD"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefX"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefdict"; ValueType: string; ValueData: "FEFCON9000.Archive"; Flags: uninsdeletekey; Tasks: fileassoc

; Optional .zip and .gz associations (natively decompressible in pure FEF9!)
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive"; ValueType: string; ValueData: "Compressed Archive (FEFCON9000)"; Flags: uninsdeletekey; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive\DefaultIcon"; ValueType: string; ValueData: "{app}\assets\fefcon9000_file.ico"; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive\shell\open"; ValueType: string; ValueData: "Open in FEFCON9000"; Tasks: fileassoc_compat; Components: gui
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive\shell\open\command"; ValueType: string; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: fileassoc_compat; Components: gui
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive\shell\extract"; ValueType: string; ValueData: "Extract with FEFcon"; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CompatArchive\shell\extract\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" x ""%1"" ""-o%1_extracted"""; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\.zip"; ValueType: string; ValueData: "FEFCON9000.CompatArchive"; Flags: uninsdeletekey; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\.gz"; ValueType: string; ValueData: "FEFCON9000.CompatArchive"; Flags: uninsdeletekey; Tasks: fileassoc_compat

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent; Components: gui

[Code]
var
  WebLinkLabel: TNewStaticText;
  GitHubLinkLabel: TNewStaticText;

procedure WebLinkClick(Sender: TObject);
var
  ErrorCode: Integer;
begin
  ShellExec('open', '{#MyAppURL}', '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
end;

procedure GitHubLinkClick(Sender: TObject);
var
  ErrorCode: Integer;
begin
  ShellExec('open', '{#MyGitHubURL}', '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
end;

procedure InitializeWizard();
begin
  WebLinkLabel := TNewStaticText.Create(WizardForm);
  WebLinkLabel.Parent := WizardForm;
  WebLinkLabel.Caption := 'frankforrester.com';
  WebLinkLabel.Font.Color := clBlue;
  WebLinkLabel.Font.Style := [fsUnderline];
  WebLinkLabel.Cursor := crHand;
  WebLinkLabel.Left := ScaleX(18);
  WebLinkLabel.Top := WizardForm.BackButton.Top + ScaleY(4);
  WebLinkLabel.OnClick := @WebLinkClick;

  GitHubLinkLabel := TNewStaticText.Create(WizardForm);
  GitHubLinkLabel.Parent := WizardForm;
  GitHubLinkLabel.Caption := 'github.com/ciphersson';
  GitHubLinkLabel.Font.Color := clBlue;
  GitHubLinkLabel.Font.Style := [fsUnderline];
  GitHubLinkLabel.Cursor := crHand;
  GitHubLinkLabel.Left := WebLinkLabel.Left + WebLinkLabel.Width + ScaleX(16);
  GitHubLinkLabel.Top := WebLinkLabel.Top;
  GitHubLinkLabel.OnClick := @GitHubLinkClick;
end;

procedure AddDirToUserPath(Dir: String);
var
  OldPath: String;
  CheckPath: String;
  CheckDir: String;
begin
  if not RegQueryStringValue(HKEY_CURRENT_USER, 'Environment', 'Path', OldPath) then
    OldPath := '';
  CheckPath := ';' + Uppercase(OldPath) + ';';
  CheckDir := ';' + Uppercase(Dir) + ';';
  if Pos(CheckDir, CheckPath) = 0 then
  begin
    if OldPath <> '' then
      RegWriteExpandStringValue(HKEY_CURRENT_USER, 'Environment', 'Path', OldPath + ';' + Dir)
    else
      RegWriteExpandStringValue(HKEY_CURRENT_USER, 'Environment', 'Path', Dir);
  end;
end;

procedure RemoveDirFromUserPath(Dir: String);
var
  OldPath: String;
  NewPath: String;
  Target: String;
  P: Integer;
begin
  if not RegQueryStringValue(HKEY_CURRENT_USER, 'Environment', 'Path', OldPath) then
    Exit;
  Target := Uppercase(Dir);
  NewPath := OldPath;
  P := Pos(';' + Target, Uppercase(NewPath));
  if P > 0 then
    Delete(NewPath, P, Length(Dir) + 1)
  else if Pos(Target + ';', Uppercase(NewPath)) = 1 then
    Delete(NewPath, 1, Length(Dir) + 1)
  else if Uppercase(NewPath) = Target then
    NewPath := '';
  if NewPath <> OldPath then
    RegWriteExpandStringValue(HKEY_CURRENT_USER, 'Environment', 'Path', NewPath);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('addtopath') then
    AddDirToUserPath(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    RemoveDirFromUserPath(ExpandConstant('{app}'));
end;
