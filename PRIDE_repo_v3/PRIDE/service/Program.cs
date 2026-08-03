// Program.cs
// Entry point service Windows. Ini yang membuat "otomatis terbuka ketika
// PC nyala" -- didaftarkan sebagai Windows Service (jalan sebelum user
// login) sehingga brain Python + shell Tauri sudah siap begitu desktop
// muncul.
//
// Install sebagai service (dari PowerShell admin, setelah publish):
//   sc.exe create PrideService binPath= "C:\Pride\PrideService.exe"
//   sc.exe config PrideService start= auto
//   sc.exe start PrideService

using PrideService;

IHost host = Host.CreateDefaultBuilder(args)
    .UseWindowsService(options =>
    {
        options.ServiceName = "PRIDE Service";
    })
    .ConfigureServices(services =>
    {
        services.AddHostedService<Worker>();
    })
    .Build();

await host.RunAsync();
