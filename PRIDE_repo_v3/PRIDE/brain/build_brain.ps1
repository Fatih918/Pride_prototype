# build_brain.ps1
# Membuild brain Python jadi SATU file brain.exe yang berdiri sendiri.
# Setelah ini, mesin end-user TIDAK butuh Python/pip/venv terpasang sama
# sekali -- ini menghilangkan sebagian besar sumber error yang muncul
# karena path user mengandung spasi (venv & pip termasuk yang paling
# rewel soal itu).
#
# Jalankan di Windows, dari folder brain/:
#   cd brain
#   .\build_brain.ps1
#
# Hasil: brain\dist\brain.exe

$ErrorActionPreference = "Stop"

Write-Host "== Membuat virtual env sementara untuk build ==" -ForegroundColor Cyan
python -m venv .build_venv
& ".\.build_venv\Scripts\pip.exe" install -r requirements.txt
& ".\.build_venv\Scripts\pip.exe" install pyinstaller

Write-Host "== Menjalankan PyInstaller ==" -ForegroundColor Cyan
# --onefile: satu exe portable
# --name brain: nama output tetap "brain.exe" apapun nama foldernya
# --paths .: supaya import "core.xxx" / "api.xxx" tetap ketemu
& ".\.build_venv\Scripts\pyinstaller.exe" `
    --onefile `
    --name brain `
    --paths . `
    --hidden-import uvicorn.logging `
    --hidden-import uvicorn.loops.auto `
    --hidden-import uvicorn.protocols.http.auto `
    --hidden-import uvicorn.protocols.websockets.auto `
    --hidden-import uvicorn.lifespan.on `
    main.py

Write-Host "== Selesai. Output: brain\dist\brain.exe ==" -ForegroundColor Green
