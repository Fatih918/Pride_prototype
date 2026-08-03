"""
self_modify.py
Mekanisme "tambah fitur otomatis kalau diminta".
Alurnya sengaja dibuat berlapis (bukan langsung exec kode dari LLM
begitu saja) supaya aman:

  1. user minta fitur -> reasoner bikin spesifikasi (nama, deskripsi, kode)
  2. self_modify.propose_plugin() menulis ke plugins/_pending/<name>.py
  3. (opsional tapi disarankan) user approve lewat UI
  4. self_modify.commit_plugin() pindahkan ke plugins/ dan panggil
     plugin_loader.reload()

Kenapa perlu tahap approve: kode yang ditulis otomatis oleh LLM tetap
kode arbitrer yang akan dieksekusi di komputer user -> harus ada gerbang
persetujuan manusia sebelum aktif, terutama untuk fitur yang menyentuh
filesystem/network/proses lain.
"""

from __future__ import annotations
from pathlib import Path
import textwrap

from core.plugin_loader import plugin_loader, PLUGIN_DIR

PENDING_DIR = PLUGIN_DIR / "_pending"
PENDING_DIR.mkdir(parents=True, exist_ok=True)

PLUGIN_TEMPLATE = '''\
"""
Auto-generated plugin: {name}
{description}
"""

def {func_name}(**kwargs):
{body}

def register(action_registry):
    action_registry.register("{name}", {func_name}, "{description}")
'''


class SelfModify:
    def propose_plugin(self, name: str, description: str, body_code: str) -> Path:
        """body_code: isi fungsi Python (sudah diberi indent 4 spasi oleh caller
        atau akan di-indent otomatis di sini)."""
        indented_body = textwrap.indent(body_code.strip(), "    ")
        content = PLUGIN_TEMPLATE.format(
            name=name,
            description=description.replace('"', "'"),
            func_name=f"action_{name}",
            body=indented_body or "    pass",
        )
        target = PENDING_DIR / f"{name}.py"
        target.write_text(content, encoding="utf-8")
        return target

    def list_pending(self) -> list[str]:
        return [p.stem for p in PENDING_DIR.glob("*.py")]

    def commit_plugin(self, name: str) -> bool:
        src = PENDING_DIR / f"{name}.py"
        if not src.exists():
            return False
        dest = PLUGIN_DIR / f"{name}.py"
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        src.unlink()
        plugin_loader.reload(name)
        return True

    def reject_plugin(self, name: str) -> bool:
        src = PENDING_DIR / f"{name}.py"
        if src.exists():
            src.unlink()
            return True
        return False


self_modify = SelfModify()
