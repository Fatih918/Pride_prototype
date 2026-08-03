// Worker.cs
// Supervisor proses. Tanggung jawab:
//  - start brain.exe & PRIDE.exe (shell) saat service start
//  - health-check periodik, restart otomatis kalau salah satu crash
//
// PENTING soal path: semua lokasi dihitung relatif ke folder tempat
// PrideService.exe ini sendiri berada (AppContext.BaseDirectory), BUKAN
// hardcoded "C:\Pride". Ini dua alasan sekaligus:
//   1. Installer (Inno Setup) boleh memasang PRIDE di folder mana pun,
//      termasuk folder yang mengandung spasi di namanya.
//   2. ProcessStartInfo.FileName/WorkingDirectory diisi lewat properti
//      terpisah (bukan digabung jadi satu string command line), jadi
//      .NET yang menangani quoting -- spasi di path tidak pernah
//      memecah argumen seperti kalau kita salah pakai `cmd /C "..."`.

using System.Diagnostics;

namespace PrideService;

public class Worker : BackgroundService
{
    private readonly ILogger<Worker> _logger;
    private readonly string _installRoot;
    private Process? _brainProcess;
    private Process? _shellProcess;

    public Worker(ILogger<Worker> logger)
    {
        _logger = logger;
        // Folder tempat PrideService.exe berada, mis:
        // "C:\Users\Muhammad Razin\AppData\Local\Pride\service"
        _installRoot = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, ".."));
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        StartBrain();
        StartShell();

        while (!stoppingToken.IsCancellationRequested)
        {
            EnsureAlive(ref _brainProcess, StartBrain, "brain");
            EnsureAlive(ref _shellProcess, StartShell, "shell");
            await Task.Delay(TimeSpan.FromSeconds(10), stoppingToken);
        }

        _brainProcess?.Kill();
        _shellProcess?.Kill();
    }

    private void EnsureAlive(ref Process? proc, Action restart, string name)
    {
        if (proc is null || proc.HasExited)
        {
            _logger.LogWarning("{Name} tidak berjalan, restart...", name);
            restart();
        }
    }

    private void StartBrain()
    {
        var brainDir = Path.Combine(_installRoot, "brain");
        var brainExe = Path.Combine(brainDir, "brain.exe");
        _brainProcess = StartProcess(brainExe, "", brainDir);
        _logger.LogInformation("Brain dimulai dari {Path}. PID={Pid}", brainExe, _brainProcess?.Id);
    }

    private void StartShell()
    {
        var shellDir = Path.Combine(_installRoot, "ui");
        var shellExe = Path.Combine(shellDir, "PRIDE.exe");
        _shellProcess = StartProcess(shellExe, "--minimized", shellDir);
        _logger.LogInformation("Shell dimulai dari {Path}. PID={Pid}", shellExe, _shellProcess?.Id);
    }

    private Process? StartProcess(string fileName, string args, string workingDir)
    {
        if (!File.Exists(fileName))
        {
            _logger.LogError("File tidak ditemukan: {Path}", fileName);
            return null;
        }

        var psi = new ProcessStartInfo
        {
            FileName = fileName,      // properti terpisah -> spasi di path aman
            Arguments = args,
            WorkingDirectory = workingDir,
            UseShellExecute = false,
            CreateNoWindow = true,
        };
        return Process.Start(psi);
    }
}
