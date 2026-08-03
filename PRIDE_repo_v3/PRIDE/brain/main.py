"""
main.py
Entrypoint brain. Dijalankan sebagai proses terpisah oleh service
autostart (lihat service/Worker.cs), lalu UI Tauri connect ke sini
lewat HTTP/WebSocket.

Jalankan manual saat development:
    uvicorn main:app --host 127.0.0.1 --port 8756 --reload
"""

import sys
import os
import multiprocessing

# Wajib untuk PyInstaller --onefile di Windows: tanpa ini, proses child
# yang di-spawn uvicorn/multiprocessing bisa bikin brain.exe membuka
# window brain.exe baru berulang-ulang (fork bomb) alih-alih jalan normal.
multiprocessing.freeze_support()

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))

from api.server import app  # noqa: E402  (re-export supaya uvicorn bisa `main:app`)

if __name__ == "__main__":
    import uvicorn

    is_frozen = getattr(sys, "frozen", False)
    if is_frozen:
        # reload=True butuh file source untuk di-watch & subprocess reimport
        # -- tidak berlaku di dalam brain.exe yang sudah dikompilasi.
        uvicorn.run(app, host="127.0.0.1", port=8756)
    else:
        uvicorn.run("main:app", host="127.0.0.1", port=8756, reload=True)
