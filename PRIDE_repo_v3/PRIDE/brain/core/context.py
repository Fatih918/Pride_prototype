"""
context.py
Modul "mengerti sistem operasi user" -> supaya PRIDE bisa kasih saran
kritis (RAM penuh, disk hampir habis, banyak startup app, dst).
Cross-platform lewat psutil + platform, tanpa shell-out yang rapuh.
"""

from __future__ import annotations
import platform
import psutil
from dataclasses import dataclass, asdict


@dataclass
class SystemSnapshot:
    os_name: str
    os_version: str
    cpu_percent: float
    ram_total_gb: float
    ram_used_percent: float
    disk_total_gb: float
    disk_used_percent: float
    battery_percent: float | None
    process_count: int

    def to_dict(self) -> dict:
        return asdict(self)


class ContextAwareness:
    def snapshot(self) -> SystemSnapshot:
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        battery = psutil.sensors_battery() if hasattr(psutil, "sensors_battery") else None

        return SystemSnapshot(
            os_name=platform.system(),
            os_version=platform.version(),
            cpu_percent=psutil.cpu_percent(interval=0.3),
            ram_total_gb=round(vm.total / (1024**3), 2),
            ram_used_percent=vm.percent,
            disk_total_gb=round(disk.total / (1024**3), 2),
            disk_used_percent=disk.percent,
            battery_percent=battery.percent if battery else None,
            process_count=len(psutil.pids()),
        )

    def critical_notes(self) -> list[str]:
        """Aturan sederhana dulu; nanti bisa digantikan reasoning LLM
        yang membaca snapshot + histori untuk saran yang lebih kontekstual."""
        s = self.snapshot()
        notes = []
        if s.ram_used_percent > 85:
            notes.append(f"RAM terpakai {s.ram_used_percent}% — pertimbangkan tutup aplikasi berat.")
        if s.disk_used_percent > 90:
            notes.append(f"Disk hampir penuh ({s.disk_used_percent}%) — perlu bersih-bersih.")
        if s.cpu_percent > 90:
            notes.append(f"CPU load tinggi ({s.cpu_percent}%) — cek proses yang boros.")
        return notes


context_awareness = ContextAwareness()
