; Compilado por construir.py
[Setup]
AppId={{6B0B3C52-6E0D-4C0B-9E57-2F6D1B7A9C41}
AppName=ytb-download
AppVersion=1.0.0
DefaultDirName={autopf}\ytb-download
DisableProgramGroupPage=yes
; instala só para o usuário atual: não pede senha de administrador
; e permite que o yt-dlp.exe se atualize
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=icone.ico
UninstallDisplayIcon={app}\ytb-download.exe
OutputDir=build
OutputBaseFilename=ytb-download-setup
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "build\dist\ytb-download\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\ytb-download"; Filename: "{app}\ytb-download.exe"
Name: "{autodesktop}\ytb-download"; Filename: "{app}\ytb-download.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ytb-download.exe"; Description: "{cm:LaunchProgram,ytb-download}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; sobras das atualizações do yt-dlp
Type: filesandordirs; Name: "{app}\bin"
