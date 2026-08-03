import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Konfigurasi standar Vite untuk Tauri: fixed port, tidak auto-open browser
// (Tauri yang buka webview-nya sendiri).
export default defineConfig({
  plugins: [react()],
  server: {
    port: 1420,
    strictPort: true,
  },
});
