"""
memory.py
Dua lapis memori:
- short_term: buffer percakapan berjalan (in-process, hilang saat restart)
- long_term : fakta/preferensi user yang persist ke disk (JSON dulu,
  gampang diganti ke SQLite/vector-db nanti tanpa ubah interface).
"""

from __future__ import annotations
import json
import time
from collections import deque
from core.paths import base_dir

LONG_TERM_PATH = base_dir() / "memory_store.json"


class Memory:
    def __init__(self, short_term_limit: int = 50) -> None:
        self.short_term: deque[dict] = deque(maxlen=short_term_limit)
        self.long_term: dict = self._load_long_term()

    def _load_long_term(self) -> dict:
        if LONG_TERM_PATH.exists():
            return json.loads(LONG_TERM_PATH.read_text(encoding="utf-8"))
        return {"facts": {}, "preferences": {}}

    def _save_long_term(self) -> None:
        LONG_TERM_PATH.write_text(json.dumps(self.long_term, indent=2, ensure_ascii=False), encoding="utf-8")

    def remember_turn(self, role: str, content: str) -> None:
        self.short_term.append({"role": role, "content": content, "ts": time.time()})

    def recent(self, n: int = 10) -> list[dict]:
        return list(self.short_term)[-n:]

    def set_fact(self, key: str, value) -> None:
        self.long_term["facts"][key] = value
        self._save_long_term()

    def get_fact(self, key: str, default=None):
        return self.long_term["facts"].get(key, default)

    def set_preference(self, key: str, value) -> None:
        self.long_term["preferences"][key] = value
        self._save_long_term()


memory = Memory()
