// Program.cs
// Automation helper. Brain Python memutuskan "apa yang mau dilakukan",
// tapi eksekusi kontrol desktop level-OS (fokus window, kirim input,
// launch game/app) dilakukan di sini lewat Win32 API -- jauh lebih
// reliable & cepat daripada automation dari Python.
//
// Diakses brain lewat HTTP lokal: http://127.0.0.1:8757/...
// Contoh dari Python: httpx.post("http://127.0.0.1:8757/launch", json={"path": "..."})

using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Net;
using System.Text.Json;

var listener = new HttpListener();
listener.Prefixes.Add("http://127.0.0.1:8757/");
listener.Start();
Console.WriteLine("PRIDE Automation listening on :8757");

while (true)
{
    var ctx = await listener.GetContextAsync();
    _ = Task.Run(() => Handle(ctx));
}

async Task Handle(HttpListenerContext ctx)
{
    try
    {
        var path = ctx.Request.Url?.AbsolutePath ?? "";
        string responseBody = "{}";

        if (path == "/launch" && ctx.Request.HttpMethod == "POST")
        {
            using var reader = new StreamReader(ctx.Request.InputStream);
            var body = JsonSerializer.Deserialize<Dictionary<string, string>>(await reader.ReadToEndAsync());
            var exePath = body?["path"] ?? "";
            Process.Start(new ProcessStartInfo(exePath) { UseShellExecute = true });
            responseBody = "{\"ok\": true}";
        }
        else if (path == "/focus-window" && ctx.Request.HttpMethod == "POST")
        {
            using var reader = new StreamReader(ctx.Request.InputStream);
            var body = JsonSerializer.Deserialize<Dictionary<string, string>>(await reader.ReadToEndAsync());
            var title = body?["title"] ?? "";
            var hwnd = Native.FindWindow(null, title);
            if (hwnd != IntPtr.Zero) Native.SetForegroundWindow(hwnd);
            responseBody = "{\"ok\": true}";
        }
        else if (path == "/list-windows")
        {
            var titles = new List<string>();
            foreach (var p in Process.GetProcesses())
            {
                if (!string.IsNullOrWhiteSpace(p.MainWindowTitle))
                    titles.Add(p.MainWindowTitle);
            }
            responseBody = JsonSerializer.Serialize(titles);
        }

        var buffer = System.Text.Encoding.UTF8.GetBytes(responseBody);
        ctx.Response.ContentType = "application/json";
        ctx.Response.ContentLength64 = buffer.Length;
        await ctx.Response.OutputStream.WriteAsync(buffer);
    }
    catch (Exception ex)
    {
        Console.WriteLine($"automation error: {ex.Message}");
        ctx.Response.StatusCode = 500;
    }
    finally
    {
        ctx.Response.Close();
    }
}

static class Native
{
    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    public static extern IntPtr FindWindow(string? lpClassName, string lpWindowName);

    [DllImport("user32.dll")]
    public static extern bool SetForegroundWindow(IntPtr hWnd);
}
