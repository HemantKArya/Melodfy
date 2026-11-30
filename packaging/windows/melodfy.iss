#ifndef MyAppVersion
  #define MyAppVersion "2.0.3"
#endif

[Setup]
AppId={{8E3C6B94-4A1E-4F27-9D5A-7B6E2A1C3F90}
AppName=Melodfy
AppVersion={#MyAppVersion}
AppVerName=Melodfy {#MyAppVersion}
AppPublisher=Hemant Kumar (@iamhemantin)
AppPublisherURL=https://melodfy.bloomeex.org/
AppSupportURL=https://github.com/HemantKArya/Melodfy/issues
AppUpdatesURL=https://github.com/HemantKArya/Melodfy/releases
DefaultDirName={autopf}\Melodfy
DefaultGroupName=Melodfy
AllowNoIcons=yes
LicenseFile=..\..\LICENSE
OutputDir=..\..\
OutputBaseFilename=Melodfy-Windows-x64-Setup
SetupIconFile=..\..\assets\melodfy_logo_rounded.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\Melodfy.exe

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\..\dist\Melodfy\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Melodfy"; Filename: "{app}\Melodfy.exe"
Name: "{group}\{cm:UninstallProgram,Melodfy}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Melodfy"; Filename: "{app}\Melodfy.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Melodfy.exe"; Description: "{cm:LaunchProgram,Melodfy}"; Flags: nowait postinstall skipifsilent
