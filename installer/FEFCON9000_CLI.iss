; FEFCON9000 v0.1.0-alpha - Dedicated Standalone CLI & MCP Server Windows Installer
; Author: Frank Forrester (http://frankforrester.com)
; GitHub: https://github.com/ciphersson
; FEF9:   https://github.com/ciphersson/FEF9

#define MyAppName "FEFCON9000 CLI"
#define MyAppVersion "0.1.0-alpha"
#define MyAppPublisher "Frank Forrester"
#define MyAppURL "http://frankforrester.com"
#define MyGitHubURL "https://github.com/ciphersson"
#define MyFEF9URL "https://github.com/ciphersson/FEF9"
#define MyCliExeName "fefcon9000.exe"

[Setup]
AppId={{8F9C9000-4E5F-4B1C-9A09-FEF9C0900002}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} v{#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyGitHubURL}
AppUpdatesURL={#MyFEF9URL}
DefaultDirName={autopf}\FEFCON9000_CLI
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
OutputBaseFilename=FEFCON9000_CLI_Setup_v{#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "addtopath"; Description: "Add fefcon9000.exe CLI to your User PATH (Recommended)"; GroupDescription: "System Integration:"
Name: "contextmenu"; Description: "Add Windows Explorer right-click menu (Compress with FEFcon)"; GroupDescription: "System Integration:"
Name: "fileassoc"; Description: "Associate .feff, .fefAI, .fefM, .fefV, .fefI, .fefD, .fefX, .fefdict with Extract with FEFcon"; GroupDescription: "File Associations:"
Name: "fileassoc_compat"; Description: "Also associate .zip and .gz archives with FEFCON9000 CLI"; GroupDescription: "File Associations:"; Flags: unchecked

[Files]
Source: "..\fefcon9000.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "EULA_AND_LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\fefcon9000.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "..\assets\fefcon9000_file.ico"; DestDir: "{app}\assets"; Flags: ignoreversion
Source: "..\docs\FEFCON9000_Technical_Report.pdf"; DestDir: "{app}\docs"; Flags: ignoreversion

[Icons]
Name: "{group}\FEFCON9000 CLI Help"; Filename: "{app}\{#MyCliExeName}"; Parameters: "help"; IconFilename: "{app}\assets\fefcon9000.ico"
Name: "{group}\FEFCON9000 Technical Report (PDF)"; Filename: "{app}\docs\FEFCON9000_Technical_Report.pdf"
Name: "{group}\frankforrester.com"; Filename: "{#MyAppURL}"
Name: "{group}\ciphersson on GitHub"; Filename: "{#MyGitHubURL}"
Name: "{group}\FEF9 Language on GitHub"; Filename: "{#MyFEF9URL}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_CLI_FEFF"; ValueType: string; ValueData: "Compress with FEFcon"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_CLI_FEFF"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\FEFCON9000_CLI_FEFF\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" a ""%1.feff"" ""%1"""; Tasks: contextmenu

Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_CLI_FEFF"; ValueType: string; ValueData: "Compress with FEFcon"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_CLI_FEFF"; ValueType: string; ValueName: "Icon"; ValueData: "{app}\assets\fefcon9000.ico"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\FEFCON9000_CLI_FEFF\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" a -ms=on ""%1.feff"" ""%1"""; Tasks: contextmenu

Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLIArchive"; ValueType: string; ValueData: "FEFCON9000 Archive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLIArchive\DefaultIcon"; ValueType: string; ValueData: "{app}\assets\fefcon9000_file.ico"; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLIArchive\shell\extract"; ValueType: string; ValueData: "Extract with FEFcon"; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLIArchive\shell\extract\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" x ""%1"" ""-o%1_extracted"""; Tasks: fileassoc

Root: HKCU; Subkey: "Software\Classes\.feff"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefAI"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefM"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefV"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefI"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefD"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefX"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc
Root: HKCU; Subkey: "Software\Classes\.fefdict"; ValueType: string; ValueData: "FEFCON9000.CLIArchive"; Flags: uninsdeletekey; Tasks: fileassoc

Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLICompat"; ValueType: string; ValueData: "Compressed Archive (FEFCON9000 CLI)"; Flags: uninsdeletekey; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLICompat\DefaultIcon"; ValueType: string; ValueData: "{app}\assets\fefcon9000_file.ico"; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLICompat\shell\extract"; ValueType: string; ValueData: "Extract with FEFcon"; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\FEFCON9000.CLICompat\shell\extract\command"; ValueType: string; ValueData: """{app}\{#MyCliExeName}"" x ""%1"" ""-o%1_extracted"""; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\.zip"; ValueType: string; ValueData: "FEFCON9000.CLICompat"; Flags: uninsdeletekey; Tasks: fileassoc_compat
Root: HKCU; Subkey: "Software\Classes\.gz"; ValueType: string; ValueData: "FEFCON9000.CLICompat"; Flags: uninsdeletekey; Tasks: fileassoc_compat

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
