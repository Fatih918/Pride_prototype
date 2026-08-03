import { FormEvent, useEffect, useState } from "react";
import { sendChat, getSystemSnapshot, SystemSnapshot } from "../api/brainClient";

interface Turn {
  role: "user" | "assistant";
  text: string;
}

function Arc({ percent, label, color }: { percent: number; label: string; color: string }) {
  const r = 42;
  const c = 2 * Math.PI * r;
  const offset = c - (percent / 100) * c;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <svg width="100" height="100" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r={r} stroke="var(--accent-soft)" strokeWidth="6" fill="none" />
        <circle
          cx="50" cy="50" r={r} stroke={color} strokeWidth="6" fill="none"
          strokeDasharray={c} strokeDashoffset={offset} strokeLinecap="round"
          transform="rotate(-90 50 50)"
          style={{ transition: "stroke-dashoffset 500ms ease" }}
        />
        <text x="50" y="55" textAnchor="middle" fill="var(--text-primary)" fontSize="18" fontFamily="var(--font-display)">
          {Math.round(percent)}%
        </text>
      </svg>
      <span style={{ fontSize: 11, letterSpacing: 1, color: "var(--text-muted)" }}>{label}</span>
    </div>
  );
}

export default function Pride() {
  const [turns, setTurns] = useState<Turn[]>([
    { role: "assistant", text: "Sistem siaga. Perintahkan sesuatu, Boss." },
  ]);
  const [input, setInput] = useState("");
  const [snapshot, setSnapshot] = useState<SystemSnapshot | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const poll = setInterval(() => {
      getSystemSnapshot().then(setSnapshot).catch(() => {});
    }, 3000);
    return () => clearInterval(poll);
  }, []);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || busy) return;
    const text = input.trim();
    setTurns((t) => [...t, { role: "user", text }]);
    setInput("");
    setBusy(true);
    try {
      const res = await sendChat(text, "pride");
      setTurns((t) => [...t, { role: "assistant", text: res.reply }]);
    } catch {
      setTurns((t) => [...t, { role: "assistant", text: "[koneksi ke brain terputus]" }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={styles.wrap}>
      <div style={styles.cornerTL} />
      <div style={styles.cornerBR} />

      <div style={styles.statusRow}>
        <Arc percent={snapshot?.cpu_percent ?? 0} label="CPU" color="var(--accent)" />
        <Arc percent={snapshot?.ram_used_percent ?? 0} label="RAM" color="var(--accent-warn)" />
        <Arc percent={snapshot?.disk_used_percent ?? 0} label="DISK" color="var(--accent)" />
      </div>

      <div style={styles.log}>
        {turns.map((t, i) => (
          <div key={i} style={styles.line}>
            <span style={{ color: t.role === "user" ? "var(--accent)" : "var(--text-muted)" }}>
              {t.role === "user" ? ">> USER" : ":: PRIDE"}
            </span>{" "}
            {t.text}
          </div>
        ))}
        {busy && <div style={styles.line}>:: PRIDE — memproses…</div>}
      </div>

      <form onSubmit={handleSubmit} style={styles.inputRow}>
        <span style={{ color: "var(--accent)", fontFamily: "var(--font-body)" }}>{">"}</span>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="masukkan perintah…"
          style={styles.input}
        />
      </form>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrap: {
    position: "relative", height: "100%", padding: 32, display: "flex",
    flexDirection: "column", gap: 24, background:
      "radial-gradient(circle at 50% 0%, var(--accent-soft) 0%, var(--bg) 60%)",
  },
  cornerTL: {
    position: "absolute", top: 12, left: 12, width: 24, height: 24,
    borderTop: "2px solid var(--accent)", borderLeft: "2px solid var(--accent)",
  },
  cornerBR: {
    position: "absolute", bottom: 12, right: 12, width: 24, height: 24,
    borderBottom: "2px solid var(--accent)", borderRight: "2px solid var(--accent)",
  },
  statusRow: { display: "flex", justifyContent: "center", gap: 32 },
  log: {
    flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 8,
    fontFamily: "var(--font-body)", fontSize: 13, padding: "12px 8px", borderTop: "1px solid var(--border)",
  },
  line: { lineHeight: 1.6 },
  inputRow: {
    display: "flex", alignItems: "center", gap: 8, borderTop: "1px solid var(--border)", paddingTop: 12,
  },
  input: {
    flex: 1, background: "transparent", border: "none", outline: "none",
    color: "var(--text-primary)", fontFamily: "var(--font-body)", fontSize: 14,
  },
};
