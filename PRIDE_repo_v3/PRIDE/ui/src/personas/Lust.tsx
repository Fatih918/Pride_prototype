import { FormEvent, useState } from "react";
import { sendChat } from "../api/brainClient";

interface Entry {
  no: number;
  role: "user" | "assistant";
  text: string;
  status: "ok" | "pending" | "error";
}

export default function Lust() {
  const [entries, setEntries] = useState<Entry[]>([
    { no: 1, role: "assistant", text: "Sistem siap. Silakan catat permintaan Anda.", status: "ok" },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || busy) return;
    const text = input.trim();
    const no = entries.length + 1;
    setEntries((t) => [...t, { no, role: "user", text, status: "ok" }]);
    setInput("");
    setBusy(true);
    try {
      const res = await sendChat(text, "lust");
      setEntries((t) => [...t, { no: no + 1, role: "assistant", text: res.reply, status: "ok" }]);
    } catch {
      setEntries((t) => [...t, { no: no + 1, role: "assistant", text: "Gagal terhubung ke brain.", status: "error" }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={styles.wrap}>
      <div style={styles.headerRow}>
        <div>
          <div style={{ fontFamily: "var(--font-display)", fontSize: 20, fontWeight: 700 }}>PRIDE — Buku Aktivitas</div>
          <div style={{ fontSize: 12, color: "var(--text-muted)" }}>Ringkasan interaksi berjalan</div>
        </div>
      </div>

      <table style={styles.table}>
        <thead>
          <tr>
            <th style={styles.th}>No</th>
            <th style={styles.th}>Sumber</th>
            <th style={styles.th}>Keterangan</th>
            <th style={styles.th}>Status</th>
          </tr>
        </thead>
        <tbody>
          {entries.map((e) => (
            <tr key={e.no} style={styles.tr}>
              <td style={styles.td}>{String(e.no).padStart(3, "0")}</td>
              <td style={styles.td}>{e.role === "user" ? "User" : "PRIDE"}</td>
              <td style={styles.td}>{e.text}</td>
              <td style={{ ...styles.td, color: e.status === "error" ? "#b3402d" : "var(--accent)" }}>
                {e.status.toUpperCase()}
              </td>
            </tr>
          ))}
          {busy && (
            <tr style={styles.tr}>
              <td style={styles.td} colSpan={4}>Memproses entri baru…</td>
            </tr>
          )}
        </tbody>
      </table>

      <form onSubmit={handleSubmit} style={styles.inputRow}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Masukkan permintaan / catatan baru…"
          style={styles.input}
        />
        <button type="submit" style={styles.btn}>Catat</button>
      </form>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrap: { height: "100%", padding: 28, display: "flex", flexDirection: "column", gap: 16 },
  headerRow: { display: "flex", justifyContent: "space-between", alignItems: "center" },
  table: { width: "100%", borderCollapse: "collapse", fontSize: 13, flex: 1, overflowY: "auto" },
  th: {
    textAlign: "left", padding: "8px 10px", borderBottom: "2px solid var(--border)",
    color: "var(--text-muted)", fontWeight: 600, fontSize: 11, letterSpacing: 0.5, textTransform: "uppercase",
  },
  tr: { borderBottom: "1px solid var(--border)" },
  td: { padding: "8px 10px", verticalAlign: "top" },
  inputRow: { display: "flex", gap: 8 },
  input: {
    flex: 1, padding: "10px 12px", border: "1px solid var(--border)", borderRadius: "var(--radius)",
    background: "var(--surface)", color: "var(--text-primary)", fontFamily: "var(--font-body)", fontSize: 13,
  },
  btn: {
    padding: "10px 16px", borderRadius: "var(--radius)", border: "none",
    background: "var(--accent)", color: "#fff", fontWeight: 600, cursor: "pointer", fontSize: 13,
  },
};
