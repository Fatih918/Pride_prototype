# PRIDE — Human-Centric OS

PRIDE adalah asisten yang jadi lapisan "manusiawi" di atas sistem operasi:
berpikir & merencanakan secara terstruktur, mengerti kondisi OS user,
bisa melihat layar, mendengar & bicara, mengontrol desktop/game, serta
bisa menambah fiturnya sendiri saat diminta — semua lewat tiga wajah UI
berbeda (Sloth, Pride, Lust) yang bisa dipilih atau diminta ganti kapan saja.

Lihat `docs/ARCHITECTURE.md` untuk penjelasan lengkap kenapa repo ini
memakai beberapa bahasa sekaligus dan bagaimana tiap bagian terhubung.

## Struktur folder

| Folder | Bahasa | Peran |
|---|---|---|
| `brain/` | Python | Reasoning, planning, memory, vision, voice, plugin system |
| `ui/` | Rust (Tauri) + React/TS | 3 UI persona: Sloth, Pride, Lust |
| `service/` | C# (.NET) | Windows Service — autostart saat PC nyala |
| `automation/` | C# | Kontrol desktop/game lewat Win32 API |
| `installer/` | Rust | Installer wizard satu-klik, tanpa terminal |
| `docs/` | — | Dokumentasi arsitektur |

## Membuat setup.exe (Windows)

Ini jalur yang menghasilkan file `.exe` yang bisa dibagikan ke user lain
tanpa mereka perlu install Python/Node/Rust/.NET sama sekali:

```powershell
.\scripts\build_all.ps1
```

Hasil akhir: **`installer\Output\PRIDE-Setup.exe`** — satu file installer.
Saat dijalankan, ini yang memasang PRIDE (termasuk **`PRIDE.exe`** sebagai
aplikasi utamanya) dan mendaftarkannya sebagai service auto-start.

Prasyarat di mesin *build* (bukan di mesin end-user): Python 3.11+,
Node.js 20+, Rust (rustup), .NET 8 SDK, dan
[Inno Setup 6](https://jrsoftware.org/isinfo.php). Detail tiap step ada
di komentar `scripts/build_all.ps1`.

### Kalau sebelumnya kamu dapat banyak error karena nama user ada spasi

Itu klasik: banyak tool lama (venv, pip versi lama, script batch yang
tidak di-quote) rewel kalau path instalasi mengandung spasi, seperti
`C:\Users\Muhammad Razin\...`. Perbaikan yang sudah masuk ke repo ini:

- **Brain sekarang di-compile jadi satu `brain.exe`** (lihat
  `brain/build_brain.ps1`) — end-user tidak perlu Python/pip/venv sama
  sekali, jadi kelas error ini hilang total untuk mereka.
- **Semua path di `service/Worker.cs` dan `installer/src/main.rs`**
  dihitung lewat `Path.Combine`/`PathBuf` dan dipanggil sebagai argumen
  terpisah ke `Process`/`Command` — bukan digabung jadi satu string,
  supaya spasi tidak pernah memutus argumen.
- **`installer/setup.iss` (Inno Setup)** dipakai sebagai cara utama bikin
  `setup.exe`, karena toolkit ini sudah teruji 20+ tahun menangani path
  berspasi dengan benar — jauh lebih aman daripada instalasi manual lewat
  banyak script.
- Kamu sendiri (developer) tetap perlu Node/Rust/.NET/Python terpasang
  saat *build*, tapi itu cuma sekali di mesinmu; hasil akhirnya
  (`PRIDE-Setup.exe`) tidak membawa masalah itu ke mesin siapa pun yang
  menjalankannya.

## Menjalankan untuk development (tanpa build installer)

Brain (wajib nyala duluan, semua komponen lain bicara ke sini):

```powershell
cd brain
pip install -r requirements.txt
python main.py
# brain aktif di http://127.0.0.1:8756
```

UI (Tauri + React):

```powershell
cd ui
npm install
npm run tauri dev
```

Automation helper (opsional, untuk fitur kontrol desktop/game):

```powershell
cd automation
dotnet run
```

Service (hanya perlu untuk uji autostart, biasanya di-skip saat dev
harian — jalankan brain & ui manual seperti di atas):

```powershell
cd service
dotnet run
```

## Status skeleton ini

Ini kerangka kerja fungsional, bukan produk jadi. Yang sudah nyata jalan
kalau dependency di-install: brain FastAPI (chat, plan, snapshot OS,
screen capture, plugin propose/commit), UI React 3-persona dengan live
system HUD di persona Pride. Yang masih perlu diisi sesuai kebutuhanmu:

- Kredensial/koneksi ke LLM sungguhan di `core/reasoner.py`
  (`model_manager.complete`).
- Wiring wake-word untuk voice always-on.
- Auto-switch persona dari voice/chat command (jalur event sudah siap,
  tinggal disambungkan — lihat catatan di `docs/ARCHITECTURE.md`).
- Ikon `.ico`/`.icns` asli untuk `PRIDE.exe` (folder `ui/src-tauri/icons/`
  masih perlu diisi file ikon sungguhan, saat ini belum ada).
