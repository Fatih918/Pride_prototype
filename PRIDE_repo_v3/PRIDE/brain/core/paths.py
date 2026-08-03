"""
paths.py
Resolusi path yang aman baik saat brain dijalankan sebagai skrip Python
biasa maupun sebagai brain.exe hasil PyInstaller.

Kenapa ini penting: PyInstaller --onefile mengekstrak isinya ke folder
temp sementara saat runtime. Kalau plugins/ dan memory_store.json
dihitung relatif ke __file__, keduanya akan "hilang" (ke folder temp
yang terhapus) begitu proses berhenti. Modul ini memastikan keduanya
selalu berada di sebelah brain.exe (atau di brain/ saat development),
supaya data persist antar restart -- ini juga menghindari masalah path
mengandung spasi karena kita selalu memakai objek Path, bukan string
yang digabung manual.
"""

from __future__ import annotations
import sys
from pathlib import Path


def base_dir() -> Path:
    """Folder tempat brain.exe berada (production) atau folder brain/
    (development, dijalankan lewat `python main.py`)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent  # brain/core/paths.py -> brain/


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path
