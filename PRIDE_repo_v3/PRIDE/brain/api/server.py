"""
server.py
Jembatan antara brain (Python) dan dunia luar (UI Tauri, service C#,
automation C#). Semua komunikasi lewat HTTP/WebSocket lokal
(127.0.0.1:8756) -- tidak exposed ke network luar secara default.

Endpoint utama:
  POST /chat            -> kirim teks, dapat balasan + plan
  GET  /system/snapshot -> info OS untuk ditampilkan di UI (mis. persona Lust)
  GET  /screen/capture  -> screenshot base64 (dipakai fitur "melihat layar")
  WS   /events          -> live progress plan/step untuk animasi UI
  POST /plugins/propose -> minta PRIDE bikin fitur baru (self-modify)
  POST /plugins/commit  -> user approve fitur baru jadi aktif
"""

from __future__ import annotations
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
import asyncio

from core.conversation import conversation
from core.context import context_awareness
from core.event_bus import event_bus
from core.self_modify import self_modify
from core.plugin_loader import plugin_loader

app = FastAPI(title="PRIDE Brain")


class ChatRequest(BaseModel):
    text: str
    persona: str = "sloth"


class ProposePluginRequest(BaseModel):
    name: str
    description: str
    body_code: str


@app.on_event("startup")
async def startup() -> None:
    plugin_loader.load_all()


@app.post("/chat")
async def chat(req: ChatRequest) -> dict:
    return await conversation.handle_turn(req.text, persona=req.persona)


@app.get("/system/snapshot")
async def system_snapshot() -> dict:
    return context_awareness.snapshot().to_dict()


@app.get("/screen/capture")
async def screen_capture_endpoint() -> dict:
    from vision.screen_capture import screen_capture
    return {"image_base64": screen_capture.grab_as_base64_png()}


@app.post("/plugins/propose")
async def propose_plugin(req: ProposePluginRequest) -> dict:
    path = self_modify.propose_plugin(req.name, req.description, req.body_code)
    return {"pending_file": str(path)}


@app.post("/plugins/commit/{name}")
async def commit_plugin(name: str) -> dict:
    ok = self_modify.commit_plugin(name)
    return {"committed": ok}


@app.websocket("/events")
async def events_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    queue: asyncio.Queue = asyncio.Queue()

    async def forward(payload: dict) -> None:
        await queue.put(payload)

    for evt in ("plan.started", "step.started", "step.finished", "plan.finished"):
        event_bus.subscribe(evt, forward)

    try:
        while True:
            payload = await queue.get()
            await websocket.send_json(payload)
    except WebSocketDisconnect:
        for evt in ("plan.started", "step.started", "step.finished", "plan.finished"):
            event_bus.unsubscribe(evt, forward)
