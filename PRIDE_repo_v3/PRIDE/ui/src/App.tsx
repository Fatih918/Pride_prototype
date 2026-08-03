import { useState } from "react";
import "./theme.css";
import Sloth from "./personas/Sloth";
import Pride from "./personas/Pride";
import Lust from "./personas/Lust";

type Persona = "sloth" | "pride" | "lust";

const PERSONA_LABEL: Record<Persona, string> = {
  sloth: "Sloth · Asisten",
  pride: "Pride · HUD",
  lust: "Lust · Akuntan",
};

export default function App() {
  const [persona, setPersona] = useState<Persona>("sloth");

  const PersonaView = { sloth: Sloth, pride: Pride, lust: Lust }[persona];

  return (
    <div data-persona={persona} style={{ height: "100vh", display: "flex", flexDirection: "column" }}>
      <div style={switcherBar}>
        {(Object.keys(PERSONA_LABEL) as Persona[]).map((p) => (
          <button
            key={p}
            onClick={() => setPersona(p)}
            style={{
              ...switcherBtn,
              opacity: p === persona ? 1 : 0.55,
              borderBottom: p === persona ? "2px solid var(--accent)" : "2px solid transparent",
            }}
          >
            {PERSONA_LABEL[p]}
          </button>
        ))}
      </div>
      <div style={{ flex: 1, overflow: "hidden" }}>
        <PersonaView />
      </div>
    </div>
  );
}

const switcherBar: React.CSSProperties = {
  display: "flex", gap: 4, padding: "8px 16px", background: "var(--surface)",
  borderBottom: "1px solid var(--border)",
};

const switcherBtn: React.CSSProperties = {
  background: "transparent", border: "none", padding: "8px 12px", cursor: "pointer",
  color: "var(--text-primary)", fontFamily: "var(--font-body)", fontSize: 13, fontWeight: 600,
};
