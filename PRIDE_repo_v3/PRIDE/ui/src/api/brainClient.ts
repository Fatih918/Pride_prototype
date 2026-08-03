// brainClient.ts
// Satu-satunya tempat UI bicara ke brain Python (127.0.0.1:8756).
// Dipisah dari komponen persona supaya ganti UI tidak pernah menyentuh
// logika komunikasi.

const BASE_URL = "http://127.0.0.1:8756";

export interface ChatResponse {
  reply: string;
  plan: {
    id: string;
    goal: string;
    progress: number;
    steps: { id: string; description: string; status: string; error: string | null }[];
  };
  critical_notes: string[];
}

export interface SystemSnapshot {
  os_name: string;
  os_version: string;
  cpu_percent: number;
  ram_total_gb: number;
  ram_used_percent: number;
  disk_total_gb: number;
  disk_used_percent: number;
  battery_percent: number | null;
  process_count: number;
}

export async function sendChat(text: string, persona: string): Promise<ChatResponse> {
  const res = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, persona }),
  });
  if (!res.ok) throw new Error(`brain error: ${res.status}`);
  return res.json();
}

export async function getSystemSnapshot(): Promise<SystemSnapshot> {
  const res = await fetch(`${BASE_URL}/system/snapshot`);
  return res.json();
}

export async function getScreenCapture(): Promise<string> {
  const res = await fetch(`${BASE_URL}/screen/capture`);
  const data = await res.json();
  return data.image_base64 as string;
}

export function connectEvents(onEvent: (payload: unknown) => void): WebSocket {
  const ws = new WebSocket(`ws://127.0.0.1:8756/events`);
  ws.onmessage = (msg) => onEvent(JSON.parse(msg.data));
  return ws;
}
