"""
planner.py
Sistem planning terstruktur. Setiap permintaan besar ("tambahkan fitur X",
"buka semua tools kerja pagi ini") dipecah jadi Plan -> list of Step,
dengan status & dependency, supaya brain bisa jalan multi-step tanpa
kehilangan konteks dan bisa dilaporkan progressnya ke UI (persona Pride/Lust).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4
import time


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Step:
    description: str
    action: str  # nama action di action_registry
    params: dict = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)  # id step lain
    id: str = field(default_factory=lambda: uuid4().hex[:8])
    status: StepStatus = StepStatus.PENDING
    result: object | None = None
    error: str | None = None


@dataclass
class Plan:
    goal: str
    steps: list[Step] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid4().hex[:8])
    created_at: float = field(default_factory=time.time)

    def next_runnable(self) -> Step | None:
        done_ids = {s.id for s in self.steps if s.status == StepStatus.DONE}
        for step in self.steps:
            if step.status != StepStatus.PENDING:
                continue
            if all(dep in done_ids for dep in step.depends_on):
                return step
        return None

    def is_finished(self) -> bool:
        return all(s.status in (StepStatus.DONE, StepStatus.SKIPPED, StepStatus.FAILED) for s in self.steps)

    def progress(self) -> float:
        if not self.steps:
            return 1.0
        done = sum(1 for s in self.steps if s.status == StepStatus.DONE)
        return done / len(self.steps)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "goal": self.goal,
            "progress": self.progress(),
            "steps": [
                {
                    "id": s.id,
                    "description": s.description,
                    "status": s.status.value,
                    "error": s.error,
                }
                for s in self.steps
            ],
        }


class Planner:
    """
    Planner ini sengaja dipisah dari Reasoner: Reasoner yang memutuskan
    "apa yang perlu dilakukan" (pakai LLM), Planner yang menyusun itu
    jadi struktur Step yang bisa dieksekusi & dilacak Executor.
    """

    def __init__(self) -> None:
        self.active_plans: dict[str, Plan] = {}

    def create_plan(self, goal: str, steps: list[dict]) -> Plan:
        plan = Plan(goal=goal)
        for s in steps:
            plan.steps.append(
                Step(
                    description=s["description"],
                    action=s["action"],
                    params=s.get("params", {}),
                    depends_on=s.get("depends_on", []),
                )
            )
        self.active_plans[plan.id] = plan
        return plan

    def get_plan(self, plan_id: str) -> Plan | None:
        return self.active_plans.get(plan_id)


planner = Planner()
