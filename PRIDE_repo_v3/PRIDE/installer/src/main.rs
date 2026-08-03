// main.rs — PRIDE Installer
//
// Ini yang memenuhi target "instalasi otomatis tanpa user menyentuh
// terminal". Dijalankan sebagai .exe biasa (double-click), GUI wizard
// sederhana, lalu di background:
//   1. download/copy komponen (brain, ui, service, automation)
//   2. extract ke %LOCALAPPDATA%\Pride
//   3. daftarkan PrideService sebagai Windows Service (auto-start)
//   4. selesai -> tawarkan buka PRIDE sekarang
//
// Kenapa Rust: satu binary kecil, tidak butuh .NET/Python runtime
// terpasang duluan di mesin user, cocok untuk jadi "pintu masuk" instalasi.

use eframe::egui;
use std::path::PathBuf;
use std::process::Command;

/// Komponen yang disalin, dalam urutan. `bundle/<folder>` harus ada di
/// sebelah pride-installer.exe (hasil build masing-masing komponen
/// dikumpulkan ke sana lebih dulu oleh scripts/build_all.ps1).
const COMPONENTS: [&str; 4] = ["brain", "ui", "service", "automation"];

#[derive(Default)]
struct InstallerApp {
    status: String,
    step_index: usize,
    installing: bool,
    done: bool,
    error: Option<String>,
}

impl eframe::App for InstallerApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        egui::CentralPanel::default().show(ctx, |ui| {
            ui.heading("PRIDE Installer");
            ui.label("Human-Centric OS assistant");
            ui.separator();

            if !self.installing && !self.done {
                ui.label("Klik tombol di bawah untuk memasang PRIDE secara otomatis.");
                ui.label(format!("Lokasi instalasi: {}", install_dir().display()));
                if ui.button("Pasang Sekarang").clicked() {
                    self.installing = true;
                    self.step_index = 0;
                    self.status = "Menyiapkan folder instalasi...".into();
                }
            }

            if self.installing && !self.done {
                let total = COMPONENTS.len() as f32;
                ui.add(egui::ProgressBar::new(self.step_index as f32 / total).show_percentage());
                ui.label(&self.status);

                if self.step_index < COMPONENTS.len() {
                    let component = COMPONENTS[self.step_index];
                    self.status = format!("Memasang {component}...");

                    let bundle_dir = current_exe_dir().join("bundle").join(component);
                    let target_dir = install_dir().join(component);

                    if bundle_dir.exists() {
                        if let Err(e) = copy_dir_recursive(&bundle_dir, &target_dir) {
                            self.error = Some(format!("Gagal menyalin {component}: {e}"));
                        }
                    }
                    self.step_index += 1;
                } else {
                    register_service(&install_dir());
                    self.done = true;
                    self.status = "Instalasi selesai!".into();
                }
                ctx.request_repaint();
            }

            if let Some(err) = &self.error {
                ui.colored_label(egui::Color32::RED, err);
            }

            if self.done {
                ui.colored_label(egui::Color32::GREEN, "PRIDE berhasil dipasang.");
                if ui.button("Buka PRIDE").clicked() {
                    launch_pride();
                }
            }
        });
    }
}

fn current_exe_dir() -> PathBuf {
    std::env::current_exe()
        .ok()
        .and_then(|p| p.parent().map(|p| p.to_path_buf()))
        .unwrap_or_else(|| PathBuf::from("."))
}

// NOTE: Untuk kebanyakan kasus, gunakan installer/setup.iss (Inno Setup)
// sebagai cara utama membuat setup.exe -- lebih teruji dan lebih sedikit
// kode untuk dirawat dibanding installer custom ini. File ini tetap
// disediakan sebagai alternatif kalau butuh wizard custom berbasis Rust.
//
// Semua path di bawah dipegang sebagai PathBuf (bukan string yang
// digabung dengan "+"), dan setiap Command dipanggil dengan argumen
// terpisah (.arg()/.args()) -- Rust yang menangani quoting untuk child
// process, jadi folder instalasi yang mengandung spasi (mis. profil user
// "Muhammad Razin") tetap aman.

fn install_dir() -> PathBuf {
    dirs::data_local_dir()
        .unwrap_or_else(|| PathBuf::from("."))
        .join("Pride")
}

/// Salin folder sumber (hasil build: brain/dist, ui/src-tauri/target/release,
/// service/bin/Release/..., automation/bin/Release/...) ke folder instalasi.
/// Dipanggil terpisah per komponen supaya progress bar bisa akurat.
fn copy_dir_recursive(src: &PathBuf, dst: &PathBuf) -> std::io::Result<()> {
    std::fs::create_dir_all(dst)?;
    for entry in std::fs::read_dir(src)? {
        let entry = entry?;
        let file_type = entry.file_type()?;
        let dst_path = dst.join(entry.file_name());
        if file_type.is_dir() {
            copy_dir_recursive(&entry.path(), &dst_path)?;
        } else {
            std::fs::copy(entry.path(), dst_path)?;
        }
    }
    Ok(())
}

fn register_service(install_path: &PathBuf) {
    // sc.exe create butuh privilege admin; installer perlu manifest
    // requireAdministrator (lihat installer/manifest.xml) supaya UAC
    // prompt sekali di awal, setelah itu semua otomatis tanpa terminal.
    let exe = install_path.join("service").join("PrideService.exe");
    let _ = Command::new("sc.exe")
        .args(["create", "PrideService", "binPath="])
        .arg(&exe) // arg terpisah -> path berspasi otomatis di-quote oleh Rust
        .args(["start=", "auto"])
        .output();
    let _ = Command::new("sc.exe").args(["start", "PrideService"]).output();
}

fn launch_pride() {
    let path = install_dir().join("ui").join("PRIDE.exe");
    let _ = Command::new(path).spawn();
}

fn main() -> eframe::Result<()> {
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default().with_inner_size([420.0, 260.0]),
        ..Default::default()
    };
    eframe::run_native(
        "PRIDE Installer",
        options,
        Box::new(|_cc| Box::<InstallerApp>::default()),
    )
}
