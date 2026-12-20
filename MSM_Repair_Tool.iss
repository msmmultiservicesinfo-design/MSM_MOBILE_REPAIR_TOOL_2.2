#define MyAppName "MSM MOBILE REPAIR TOOL"
#define MyAppVersion "2.2.0"
#define MyAppPublisher "MSM, LDA"
#define MyAppExeName "MSM_MOBILE_REPAIR_TOOL.exe"

[Setup]
AppId={{A42D47E2-8A31-4D76-9B1A-2E6D9E0A2202}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\MSM Mobile Repair Tool
DefaultGroupName=MSM MOBILE REPAIR TOOL
DisableProgramGroupPage=yes
OutputDir=output
OutputBaseFilename=MSM_MOBILE_REPAIR_TOOL_2.2_Setup
SetupIconFile=..\assets\msm_icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64
Uninstallable=yes
CloseApplications=yes
RestartApplications=no
; A assinatura Authenticode será adicionada após emissão do certificado OV/EV.
; Não declarar SignTool aqui enquanto não existir certificado válido instalado.

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho no Ambiente de Trabalho"; GroupDescription: "Atalhos:"; Flags: checkedonce

[Files]
Source: "..\dist\MSM_MOBILE_REPAIR_TOOL.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\MSM MOBILE REPAIR TOOL"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\MSM MOBILE REPAIR TOOL"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Iniciar MSM MOBILE REPAIR TOOL"; Flags: postinstall nowait skipifsilent
