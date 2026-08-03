"""
executor.py
Menjalankan Plan step demi step lewat action_registry, menghormati
depends_on, dan mempublikasikan progress ke event_bus supaya UI
(Sloth/Pride/Lust) bisa update real-time.
"""

from __future__ import annotations
import logging
from core.planner import Plan, StepStatus
from core.action_registry import action_registry
from core.event_bus import event_bus

logger = logging.getLogger("pride.executor")


class Executor:
    async def run(self, plan: Plan) -> Plan:
        await event_bus.publish("plan.started", plan.to_dict())

        while not plan.is_finished():
            step = plan.next_runnable()
            if step is None:
                break

            step.status = StepStatus.RUNNING
            await event_bus.publish("step.started", {"plan_id": plan.id, "step_id": step.id})

            try:
                handler = action_registry.get(step.action)
                if handler is None:
                    raise ValueError(f"action '{step.action}' tidak terdaftar")
                step.result = await action_registry.call(step.action, **step.params)
                step.status = StepStatus.DONE
            except Exception as exc:  # noqa: BLE001 - kita mau tangkap semua & lapor, bukan crash
                step.status = StepStatus.FAILED
                step.error = str(exc)
                logger.exception(f"step {step.id} gagal")

            await event_bus.publish(
                "step.finished",
                {"plan_id": plan.id, "step_id": step.id, "status": step.status.value},
            )

        await event_bus.publish("plan.finished", plan.to_dict())
        return plan


executor = Executor()
