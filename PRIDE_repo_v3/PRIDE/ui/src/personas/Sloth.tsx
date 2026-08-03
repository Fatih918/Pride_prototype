import { FormEvent, useState } from "react";
import { sendChat, ChatResponse } from "../api/brainClient";

interface Turn {
  role: "user" | "assistant";
  text: string;
}

export default function Sloth() {
  const [turns, setTurns] = useState<Turn[]>([
    { role: "assistant", text: "Hai, aku PRIDE. Ada yang bisa kubantu hari ini?" },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || busy) return;
    const text = input.trim();
    setTurns((t) => [...t, { role: "user", text }]);
    setInput("");
    setBusy(true);
    try {
      const res: ChatResponse = await sendChat(text, "sloth");
      setTurns((t) => [...t, { role: "assistant", text: res.reply }]);
    } catch {
      setTurns((t) => [...t, { role: "assistant", text: "Maaf, brain belum bisa dihubungi." }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={styles.wrap}>
      <div style={styles.header}>
        <div style={styles.avatar}>P</div>
        <div>
          <div style={{ fontFamily: "var(--font-display)", fontWeight: 600 }}>PRIDE</div>
          <div style={{ fontSize: 12, color: "var(--text-muted)" }}>Asisten harianmu</div>
        </div>
      </div>

      <div style={styles.log}>
        {turns.map((t, i) => (
          <div
            key={i}
            style={{
              ...styles.bubble,
              alignSelf: t.role === "user" ? "flex-end" : "flex-start",
              background: t.role === "user" ? "var(--bubble-user-bg)" : "var(--bubble-ai-bg)",
              color: t.role === "user" ? "var(--bubble-user-fg)" : "var(--bubble-ai-fg)",
            }}
          >
            {t.text}
          </div>
        ))}
        {busy && <div style={{ ...styles.bubble, background: "var(--bubble-ai-bg)" }}>mengetik…</div>}
      </div>

      <form onSubmit={handleSubmit} style={styles.inputRow}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Tulis sesuatu…"
          style={styles.input}
        />
        <button type="submit" style={styles.sendBtn}>Kirim</button>
      </form>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrap: { display: "flex", flexDirection: "column", height: "100%", maxWidth: 640, margin: "0 auto", padding: 24 },
  header: { display: "flex", alignItems: "center", gap: 12, marginBottom: 16 },
  avatar: {
    width: 40, height: 40, borderRadius: "50%", background: "var(--accent)",
    color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 700,
  },
  log: { flex: 1, display: "flex", flexDirection: "column", gap: 10, overflowY: "auto", padding: "8px 0" },
  bubble: {
    maxWidth: "75%", padding: "10px 14px", borderRadius: "var(--radius)",
    fontSize: 14, lineHeight: 1.5, boxShadow: "0 1px 2px rgba(0,0,0,0.05)",
  },
  inputRow: { display: "flex", gap: 8, marginTop: 12 },
  input: {
    flex: 1, padding: "10px 14px", borderRadius: "var(--radius)", border: "1px solid var(--border)",
    background: "var(--surface)", color: "var(--text-primary)", fontFamily: "var(--font-body)", fontSize: 14,
  },
  sendBtn: {
    padding: "10px 18px", borderRadius: "var(--radius)", border: "none",
    background: "var(--accent)", color: "#fff", fontWeight: 600, cursor: "pointer",
  },
};
