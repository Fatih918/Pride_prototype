"""
conversation.py
Titik masuk utama satu "giliran bicara" dengan user. Menyatukan:
memory (ingat histori) -> reasoner (mikir jadi plan) -> executor (jalanin)
-> memory lagi (simpan hasil). Dipanggil oleh api/server.py, baik dari
teks (chat UI) maupun dari hasil stt.transcribe (voice).
"""

from __future__ import annotations
from core.memory import memory
from core.reasoner import reasoner
from core.executor import executor
from core.action_registry import action_registry
from core.context import context_awareness


class Conversation:
    async def handle_turn(self, user_text: str, persona: str = "sloth") -> dict:
        memory.remember_turn("user", user_text)

        context = {
            "persona": persona,
            "system": context_awareness.snapshot().to_dict(),
        }

        plan = await reasoner.think(
            user_goal=user_text,
            available_actions=list(action_registry.list_actions().keys()),
            context=context,
        )

        finished_plan = await executor.run(plan)

        summary = self._summarize(finished_plan)
        memory.remember_turn("assistant", summary)

        return {
            "reply": summary,
            "plan": finished_plan.to_dict(),
            "critical_notes": context_awareness.critical_notes(),
        }

    def _summarize(self, plan) -> str:
        failed = [s for s in plan.steps if s.status.value == "failed"]
        if failed:
            return f"Sebagian selesai, tapi ada {len(failed)} step gagal: " + ", ".join(s.description for s in failed)
        return f"Selesai: {plan.goal}"


conversation = Conversation()
