// main.rs
// Shell native PRIDE. Tanggung jawab file ini SEMPIT dengan sengaja:
//  1. tampilkan webview (React UI)
//  2. pasang system tray (biar bisa "selalu jalan di background")
//  3. daftarkan autostart saat PC nyala
//  4. spawn proses brain Python saat app start, matikan saat app close
//
// Semua logika "berpikir" tetap di brain Python -- Rust di sini murni
// shell/orchestration, sesuai pembagian arsitektur.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::path::PathBuf;
use std::process::{Child, Command};
use std::sync::Mutex;
use tauri::{Manager, State};

struct BrainProcess(Mutex<Option<Child>>);

/// Mencari brain.exe yang sudah dibundle sebagai resource Tauri (lihat
/// "resources" di tauri.conf.json). Semua path di sini dipegang sebagai
/// PathBuf, bukan string yang digabung manual dengan "+", jadi aman
/// walau folder instalasi user mengandung spasi (mis. "C:\Users\Muhammad
/// Razin\AppData\Local\Pride").
fn find_brain_exe(app: &tauri::AppHandle) -> Option<PathBuf> {
    if let Ok(resource_dir) = app.path().resource_dir() {
        let bundled = resource_dir.join("brain").join("brain.exe");
        if bundled.exists() {
            return Some(bundled);
        }
    }
    None
}

fn spawn_brain(app: &tauri::AppHandle) -> Option<Child> {
    if let Some(brain_exe) = find_brain_exe(app) {
        // Production: jalankan brain.exe hasil PyInstaller langsung,
        // tidak butuh Python terinstall di mesin user sama sekali.
        return Command::new(brain_exe).spawn().ok();
    }

    // Dev-mode fallback: brain belum di-build jadi exe, jalankan lewat
    // Python biasa dari folder ../brain (dipakai saat `npm run tauri dev`).
    Command::new("python")
        .args(["main.py"])
        .current_dir("../brain")
        .spawn()
        .ok()
}

#[tauri::command]
fn brain_status(state: State<BrainProcess>) -> bool {
    state.0.lock().unwrap().is_some()
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![brain_status])
        .setup(|app| {
            let handle = app.handle();

            handle
                .plugin(tauri_plugin_autostart::init(
                    tauri_plugin_autostart::MacosLauncher::LaunchAgent,
                    Some(vec!["--minimized"]),
                ))
                .ok();

            let brain_child = spawn_brain(handle);
            app.manage(BrainProcess(Mutex::new(brain_child)));

            Ok(())
        })
        .on_window_event(|_window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                // Biarkan brain tetap hidup kalau user cuma minimize ke tray;
                // proses brain dihentikan lewat exit_requested/tray "Quit"
                // di produksi bila perilaku itu diinginkan.
            }
        })
        .run(tauri::generate_context!())
        .expect("error saat menjalankan PRIDE shell");
}
