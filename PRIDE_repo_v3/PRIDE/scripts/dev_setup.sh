#!/usr/bin/env bash
# dev_setup.sh — bootstrap cepat untuk development lokal di macOS/Linux.
#
# KAMU DI WINDOWS? Jangan pakai file ini. Pakai scripts/build_all.ps1
# (PowerShell) -- itu yang menghasilkan setup.exe dan tidak punya masalah
# path berspasi seperti script bash kalau dijalankan lewat Git Bash/WSL
# dengan path Windows.

set -e

echo "== Setup brain (Python) =="
cd "$(dirname "$0")/../brain"
python -m venv .venv 2>/dev/null || true
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate
pip install -r requirements.txt

echo "== Setup ui (Tauri + React) =="
cd ../ui
npm install

echo "Selesai. Jalankan brain: cd brain && python main.py"
echo "Jalankan UI:            cd ui && npm run tauri dev"
