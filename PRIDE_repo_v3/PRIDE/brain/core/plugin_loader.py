"""
plugin_loader.py
Scan folder plugins/ dan register semua action yang ditemukan.
Ini yang memungkinkan "penambahan fitur otomatis": self_modify.py
menulis file baru ke plugins/, lalu plugin_loader me-reload folder ini
tanpa restart seluruh brain.
"""

from __future__ import annotations
import importlib
import importlib.util
import logging
import sys
from pathlib import Path

from core.action_registry import action_registry
from core.paths import base_dir, ensure_dir

logger = logging.getLogger("pride.plugin_loader")
PLUGIN_DIR = ensure_dir(base_dir() / "plugins")


class PluginLoader:
    def __init__(self) -> None:
        self.loaded: dict[str, object] = {}

    def load_all(self) -> None:
        for path in PLUGIN_DIR.glob("*.py"):
            if path.stem.startswith("_"):
                continue
            self.load_one(path)

    def load_one(self, path: Path) -> None:
        module_name = f"plugins.{path.stem}"
        try:
            spec = importlib.util.spec_from_file_location(module_name, path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)  # type: ignore[union-attr]

            if hasattr(module, "register"):
                module.register(action_registry)

            self.loaded[path.stem] = module
            logger.info(f"plugin dimuat: {path.stem}")
        except Exception:
            logger.exception(f"gagal load plugin {path}")

    def reload(self, plugin_name: str) -> None:
        path = PLUGIN_DIR / f"{plugin_name}.py"
        if path.exists():
            self.load_one(path)


plugin_loader = PluginLoader()
