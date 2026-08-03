; setup.iss — PRIDE Installer (Inno Setup)
;
; Ini cara yang DISARANKAN untuk menghasilkan setup.exe, dibanding
; installer custom di installer/src/main.rs. Inno Setup sudah dipakai
; jutaan installer Windows selama 20+ tahun dan sudah teruji menangani
; kasus seperti nama folder/profil user yang mengandung spasi -- jadi
; kita tidak perlu menulis ulang logic quoting sendiri yang rawan bug.
;
; Cara pakai:
;   1. Install Inno Setup (gratis): https://jrsoftware.org/isinfo.php
;   2. Build dulu semua komponen (lihat scripts/build_all.ps1) sehingga
;      folder-folder di bawah "Source:" ini benar-benar ada isinya.
;   3. Buka file ini di Inno Setup Compiler, klik Compile.
;      Atau lewat command line:
;        "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\setup.iss
;   4. Hasil: installer\Output\PRIDE-Setup.exe  <-- ini file setup.exe-nya

#define MyAppName "PRIDE"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "PRIDE Project"
#define MyAppExeName "PRIDE.exe"

[Setup]
AppId={{8B2E1E7E-5F1B-4C1A-9C2D-PRIDEAPPIDXX}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
; Default: %LOCALAPPDATA%\Pride -- tidak butuh admin untuk install ke sini,
; dan Inno Setup sendiri yang menangani quoting path meski mengandung
; spasi (mis. "C:\Users\Muhammad Razin\AppData\Local\Pride").
DefaultDirName={localappdata}\Pride
DefaultGroupName=PRIDE
DisableProgramGroupPage=yes
OutputBaseFilename=PRIDE-Setup
OutputDir=Output
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; Service registration butuh admin sekali di awal instalasi.
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "indonesian"; MessagesFile: "compiler:Languages\Indonesian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; brain.exe hasil PyInstaller (lihat brain/build_brain.ps1)
Source: "..\brain\dist\brain.exe"; DestDir: "{app}\brain"; Flags: ignoreversion
; plugin bawaan supaya brain punya kemampuan default sejak awal
Source: "..\brain\plugins\*"; DestDir: "{app}\brain\plugins"; Flags: ignoreversion recursesubdirs createallsubdirs

; PRIDE.exe hasil `npm run tauri build` (lihat ui\src-tauri\target\release)
Source: "..\ui\src-tauri\target\release\PRIDE.exe"; DestDir: "{app}\ui"; Flags: ignoreversion

; PrideService hasil `dotnet publish -r win-x64 --self-contained true -p:PublishSingleFile=true`
Source: "..\service\bin\Release\net8.0\win-x64\publish\*"; DestDir: "{app}\service"; Flags: ignoreversion recursesubdirs createallsubdirs

; PrideAutomation hasil publish yang sama
Source: "..\automation\bin\Release\net8.0-windows\win-x64\publish\*"; DestDir: "{app}\automation"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\PRIDE"; Filename: "{app}\ui\{#MyAppExeName}"
Name: "{commondesktop}\PRIDE"; Filename: "{app}\ui\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Buat ikon di Desktop"; GroupDescription: "Ikon tambahan:"

[Run]
; Daftarkan PrideService supaya otomatis jalan setiap PC nyala.
; Quotes eksplisit di sekitar {app} penting justru KARENA path bisa
; mengandung spasi -- Inno Setup sudah menyusun perintah ini dengan benar.
Filename: "{sys}\sc.exe"; \
  Parameters: "create PrideService binPath= ""{app}\service\PrideService.exe"" start= auto"; \
  Flags: runhidden waituntilterminated

Filename: "{sys}\sc.exe"; \
  Parameters: "start PrideService"; \
  Flags: runhidden waituntilterminated

Filename: "{app}\ui\{#MyAppExeName}"; \
  Description: "Buka PRIDE sekarang"; \
  Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\sc.exe"; Parameters: "stop PrideService"; Flags: runhidden waituntilterminated
Filename: "{sys}\sc.exe"; Parameters: "delete PrideService"; Flags: runhidden waituntilterminated
