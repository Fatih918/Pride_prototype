"""
action_registry.py
Registry global untuk semua "kemampuan" PRIDE: buka app, klik, ketik,
capture layar, dsb. Plugin baru (termasuk yang dibuat otomatis oleh
self_modify.py saat user minta fitur baru) cukup register() di sini,
tanpa perlu ubah kode planner/executor.
"""

from __future__ import annotations
import asyncio
import inspect
from typing import Callable, Any


class ActionRegistry:
    def __init__(self) -> None:
        self._actions: dict[str, Callable[..., Any]] = {}
        self._descriptions: dict[str, str] = {}

    def register(self, name: str, fn: Callable[..., Any], description: str = "") -> None:
        self._actions[name] = fn
        self._descriptions[name] = description or (fn.__doc__ or "")

    def get(self, name: str) -> Callable[..., Any] | None:
        return self._actions.get(name)

    def list_actions(self) -> dict[str, str]:
        return dict(self._descriptions)

    async def call(self, name: str, **kwargs) -> Any:
        fn = self.get(name)
        if fn is None:
            raise KeyError(f"action '{name}' tidak ditemukan")
        if inspect.iscoroutinefunction(fn):
            return await fn(**kwargs)
        return await asyncio.to_thread(fn, **kwargs)


action_registry = ActionRegistry()


def _noop(**kwargs) -> dict:
    """Action default, dipakai reasoner sebagai fallback saat belum ada LLM."""
    return {"ok": True, "note": "noop", "params": kwargs}


action_registry.register("noop", _noop, "Tidak melakukan apa-apa, placeholder.")
