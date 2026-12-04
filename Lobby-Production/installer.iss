#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
[Setup]
AppName=Lobby
AppVersion={#AppVersion}
AppPublisher=Lobby
DefaultDirName={autopf}\Lobby
DefaultGroupName=Lobby
DisableProgramGroupPage=yes
OutputDir=output
OutputBaseFilename=LobbySetup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName=Lobby
[Files]
Source: "dist\Lobby\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Tasks]
Name: "autostart"; Description: "Start Lobby when Windows starts"; Flags: unchecked
[Icons]
Name: "{autodesktop}\Lobby"; Filename: "{app}\Lobby.exe"; WorkingDir: "{app}"
Name: "{group}\Lobby"; Filename: "{app}\Lobby.exe"; WorkingDir: "{app}"
Name: "{userstartup}\Lobby"; Filename: "{app}\Lobby.exe"; WorkingDir: "{app}"; Tasks: autostart
[Run]
Filename: "netsh"; Parameters: "advfirewall firewall add rule name=""Lobby"" dir=in action=allow program=""{app}\Lobby.exe"" enable=yes profile=private"; Flags: runhidden
Filename: "{app}\Lobby.exe"; Description: "Start Lobby now"; Flags: postinstall nowait skipifsilent
[UninstallRun]
Filename: "netsh"; Parameters: "advfirewall firewall delete rule name=""Lobby"""; Flags: runhidden
