[Setup]
AppId=GanohDesktop
AppName=Ganoh
AppVersion=1.0
DefaultDirName={localappdata}\Programs\Ganoh
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=GanohSetup
Compression=lzma2
SolidCompression=yes
CloseApplications=yes

[Files]
Source: "..\stage\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{userdesktop}\Ganoh"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\windows\ganoh.pyw"""; WorkingDir: "{app}"
Name: "{userprograms}\Ganoh"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\windows\ganoh.pyw"""; WorkingDir: "{app}"
