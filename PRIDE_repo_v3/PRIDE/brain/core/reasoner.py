"""
reasoner.py
Lapisan yang menerjemahkan bahasa natural user -> keputusan terstruktur.
Reasoner memanggil LLM (via model_manager) dengan system prompt yang
memaksa output JSON berisi daftar step, lalu menyerahkannya ke Planner.

Catatan penting: reasoner TIDAK langsung mengeksekusi apa pun. Ia hanya
"berpikir". Eksekusi ada di executor.py. Pemisahan ini yang bikin PRIDE
aman untuk fitur "kritis & saran" -> user bisa lihat rencana sebelum
dieksekusi.
"""

from __future__ import annotations
import json
import logging
from core.planner import planner, Plan

logger = logging.getLogger("pride.reasoner")

SYSTEM_PROMPT = """\
Kamu adalah lapisan reasoning dari PRIDE, sebuah human-centric OS assistant.
Tugasmu: ubah permintaan user jadi rencana terstruktur berupa JSON list of steps.
Setiap step punya: description, action (nama fungsi yang tersedia di action registry),
params (dict), depends_on (list id step lain, opsional).
HANYA balas JSON valid, tanpa penjelasan tambahan.
"""


class Reasoner:
    def __init__(self, model_manager=None) -> None:
        self.model_manager = model_manager

    async def think(self, user_goal: str, available_actions: list[str], context: dict | None = None) -> Plan:
        context = context or {}

        if self.model_manager is None:
            # Fallback tanpa LLM: single-step passthrough, supaya sistem tetap
            # jalan waktu development sebelum model dicolokkan.
            steps = [{"description": user_goal, "action": "noop", "params": {}}]
            return planner.create_plan(user_goal, steps)

        prompt = (
            f"Actions tersedia: {available_actions}\n"
            f"Context OS user: {context}\n"
            f"Permintaan user: {user_goal}\n"
            f"Balas JSON list of steps."
        )

        raw = await self.model_manager.complete(system=SYSTEM_PROMPT, user=prompt)

        try:
            steps = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("reasoner gagal parse JSON dari model, fallback ke single step")
            steps = [{"description": user_goal, "action": "noop", "params": {}}]

        return planner.create_plan(user_goal, steps)


reasoner = Reasoner()
