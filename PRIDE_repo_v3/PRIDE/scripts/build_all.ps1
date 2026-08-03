# build_all.ps1
# Satu perintah untuk membangun seluruh PRIDE dari source sampai
# PRIDE-Setup.exe siap dibagikan. PowerShell murni -- sengaja tidak pakai
# bash/Git Bash sama sekali, karena kombinasi bash + path Windows + nama
# folder berspasi (mis. "C:\Users\Muhammad Razin\...") adalah sumber
# paling umum dari error yang kamu alami.
#
# Prasyarat (install sekali di mesin build, BUKAN di mesin end-user):
#   - Python 3.11+          https://python.org
#   - Node.js 20+            https://nodejs.org
#   - Rust + target MSVC     https://rustup.rs
#   - .NET 8 SDK              https://dotnet.microsoft.com
#   - Inno Setup 6            https://jrsoftware.org/isinfo.php
#
# Jalankan dari root repo:
#   .\scripts\build_all.ps1
#
# Semua path di script ini memakai $PSScriptRoot dan Join-Path, BUKAN
# string yang digabung manual dengan "+" -- ini yang bikin aman dipakai
# walau lokasi repo ada di path yang mengandung spasi.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

function Step($name) {
    Write-Host ""
    Write-Host "==== $name ====" -ForegroundColor Cyan
}

# ---------- 1. Brain (Python -> brain.exe) ----------
Step "Build brain (Python -> brain.exe)"
Push-Location (Join-Path $root "brain")
& ".\build_brain.ps1"
Pop-Location

# ---------- 2. UI (Tauri -> PRIDE.exe) ----------
Step "Build UI (Tauri -> PRIDE.exe)"
Push-Location (Join-Path $root "ui")
npm install
npm run tauri build
Pop-Location

# ---------- 3. Service (C# -> PrideService.exe) ----------
Step "Build service (PrideService.exe)"
Push-Location (Join-Path $root "service")
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true
Pop-Location

# ---------- 4. Automation (C# -> PrideAutomation.exe) ----------
Step "Build automation (PrideAutomation.exe)"
Push-Location (Join-Path $root "automation")
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true
Pop-Location

# ---------- 5. Compile setup.exe lewat Inno Setup ----------
Step "Compile PRIDE-Setup.exe (Inno Setup)"
$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $iscc)) {
    Write-Host "Inno Setup tidak ditemukan di lokasi default." -ForegroundColor Yellow
    Write-Host "Install dari https://jrsoftware.org/isinfo.php lalu jalankan ulang script ini," -ForegroundColor Yellow
    Write-Host "atau compile manual: buka installer\setup.iss di Inno Setup Compiler." -ForegroundColor Yellow
    exit 1
}
& $iscc (Join-Path $root "installer\setup.iss")

Write-Host ""
Write-Host "==== SELESAI ====" -ForegroundColor Green
Write-Host "Installer ada di: installer\Output\PRIDE-Setup.exe" -ForegroundColor Green
