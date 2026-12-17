; 影藏 PolyFlix —— Windows 安装包脚本（Inno Setup 6/7）
;
; 由 build_installer.py 调用，版本号通过 /dAppVersion=<版本号> 传入：
;     ISCC.exe /dAppVersion=26.11.20 installer.iss
;
; 产物直接复用 .output\PolyFlix\（PyInstaller 的现成结果），
; 不重新打包 exe，与 build_exe.py 结果完全同源。
;
; 命名约定（遵照项目习惯）：
;   - 快捷方式 / 卸载项 / 安装向导标题：中文「影藏」（AppName）
;   - exe 文件名与安装目录：保持 PolyFlix.exe / PolyFlix（文件名不变）

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

#define MyAppName       "影藏"
#define MyAppFullName   "影藏 PolyFlix"
#define MyAppPublisher  "莫莫先生"
#define MyAppURL        "https://polyflix.sxrec.com/"
#define MyAppExeName    "PolyFlix.exe"
#define MyOutDir        ".output\PolyFlix"

[Setup]
; 固定 GUID：同一台机器再次安装会识别为同一程序，正确覆盖/升级而非并存
AppId={{AAF3ABA3-23A9-4670-A339-D01145C56E6B}}
AppName={#MyAppFullName}
AppVersion={#AppVersion}
AppVerName={#MyAppFullName} v{#AppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
; 安装目录保持 PolyFlix（文件名不变）；快捷方式名用中文「影藏」
DefaultDirName={autopf}\PolyFlix
DefaultGroupName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}（PolyFlix）v{#AppVersion}
SetupIconFile=static\polyflix-favicon.ico
LicenseFile=LICENSE
; 输出：.output\PolyFlix-v<版本号>-setup.exe
OutputDir=.output
OutputBaseFilename=PolyFlix-v{#AppVersion}-setup
; 中文安装向导
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
; 让「卸载/更改」在安装程序里可用
PrivilegesRequired=lowest
; exe 右键属性的版本信息（4 段）
VersionInfoVersion={#AppVersion}.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppFullName} 安装程序
VersionInfoProductName={#MyAppFullName}
VersionInfoProductVersion={#AppVersion}

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
; 桌面快捷方式默认勾选，名字就是中文「影藏」
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; 把 PyInstaller 输出目录整个照搬：PolyFlix.exe + _internal\...
Source: "{#MyOutDir}\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#MyOutDir}\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; 开始菜单 / 桌面快捷方式：中文「影藏」
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{group}\卸载 {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent
