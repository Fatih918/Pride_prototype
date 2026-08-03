"""
event_bus.py
Pub/sub tulang punggung komunikasi antar modul di dalam brain.
Semua modul (planner, reasoner, memory, vision, voice) saling bicara
lewat event, bukan import langsung -> gampang diganti/di-extend saat
plugin baru ditambahkan secara otomatis (self-modify).
"""

from __future__ import annotations
from collections import defaultdict
from typing import Callable, Any
import asyncio
import logging

logger = logging.getLogger("pride.event_bus")


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[..., Any]]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: Callable[..., Any]) -> None:
        self._subscribers[event_name].append(handler)
        logger.debug(f"subscribed {handler} -> {event_name}")

    def unsubscribe(self, event_name: str, handler: Callable[..., Any]) -> None:
        if handler in self._subscribers.get(event_name, []):
            self._subscribers[event_name].remove(handler)

    async def publish(self, event_name: str, payload: dict | None = None) -> None:
        payload = payload or {}
        for handler in list(self._subscribers.get(event_name, [])):
            result = handler(payload)
            if asyncio.iscoroutine(result):
                await result

    def publish_sync(self, event_name: str, payload: dict | None = None) -> None:
        """Dipakai dari kode non-async (mis. hook dari plugin lama)."""
        payload = payload or {}
        for handler in list(self._subscribers.get(event_name, [])):
            if asyncio.iscoroutinefunction(handler):
                asyncio.create_task(handler(payload))
            else:
                handler(payload)


event_bus = EventBus()
