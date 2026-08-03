# Arsitektur PRIDE

PRIDE dibangun sebagai beberapa proses kecil yang saling bicara lewat
HTTP/WebSocket lokal, bukan satu aplikasi monolitik. Ini yang membuat
tiap bagian bisa ditulis di bahasa paling cocok untuk tugasnya.

```
                    ┌─────────────────────────┐
   PC nyala  ─────► │  service/ (C# .NET)      │  Windows Service, autostart
                    │  Worker.cs supervises:   │
                    └───────────┬──────────────┘
                                │ spawn & health-check
                 ┌──────────────┼───────────────────┐
                 ▼                                   ▼
     ┌───────────────────────┐          ┌─────────────────────────┐
     │ brain/ (Python)        │◄────────►│ ui/ (Tauri: Rust+React) │
     │ FastAPI :8756           │  HTTP/WS │ 3 persona: Sloth/Pride/  │
     │ - planner, reasoner     │          │ Lust, live system HUD   │
     │ - executor, memory      │          └─────────────────────────┘
     │ - vision, voice         │
     │ - plugin_loader/        │
     │   self_modify           │
     └───────────┬─────────────┘
                 │ HTTP :8757
                 ▼
     ┌───────────────────────┐
     │ automation/ (C#)        │  Win32 API: fokus window,
     │ desktop & game control  │  launch app/game, list window
     └───────────────────────┘

     installer/ (Rust)  →  dijalankan sekali di awal, tanpa terminal,
                            memasang semua folder di atas + daftarkan
                            service.
```

## Kenapa dipisah begini

- **brain (Python)** adalah satu-satunya tempat "berpikir": planner
  menyusun step terstruktur, reasoner memanggil LLM, memory menyimpan
  konteks, self_modify menulis plugin baru saat user minta fitur baru.
  Semua ini butuh ekosistem AI yang Python punya dan bahasa lain tidak.

- **ui (Tauri: Rust + React/TS)** murni presentasi. Tiga persona adalah
  komponen React terpisah yang beda total secara visual (lihat
  `ui/src/theme.css` dan `ui/src/personas/`), tapi semua bicara ke brain
  lewat satu `brainClient.ts`. Ganti UI = ganti komponen, logika di
  brain tidak tersentuh.

- **service (C#)** yang bikin PRIDE nyala otomatis saat boot, karena
  integrasi Windows Service paling matang di .NET.

- **automation (C#)** yang benar-benar menyentuh Win32 API untuk
  kontrol desktop/game — lebih presisi & stabil dibanding automation
  dari Python.

- **installer (Rust)** karena user "tidak boleh menyentuh terminal":
  installer harus jadi satu `.exe` yang bisa di-double-click, tidak
  butuh Python/Node/.NET terpasang duluan di mesin target.

## Alur "fitur baru otomatis"

1. User minta lewat chat: "tambahkan fitur X".
2. `reasoner.py` membuat spesifikasi fitur (bukan langsung eksekusi).
3. `self_modify.propose_plugin()` menulis draft ke
   `brain/plugins/_pending/`.
4. UI menampilkan draft untuk di-approve user (gerbang keamanan penting
   — kode yang ditulis otomatis tetap kode arbitrer).
5. Setelah approve, `self_modify.commit_plugin()` memindahkan file ke
   `brain/plugins/` dan `plugin_loader` me-reload tanpa restart brain.

## Alur ganti UI

UI switcher ada di `App.tsx` (klik tombol persona). Untuk "ubah UI kalau
diminta lewat suara/chat", brain bisa publish event `ui.switch_persona`
lewat WebSocket `/events`, dan `App.tsx` tinggal subscribe event itu
untuk auto-switch — belum diimplementasi di skeleton ini, tapi jalur
komunikasinya sudah siap dipakai (lihat `connectEvents` di
`brainClient.ts`).
