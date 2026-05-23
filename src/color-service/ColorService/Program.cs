using SkiaSharp;
using System.Text.Json;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(p => p.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader());
});

var app = builder.Build();
app.UseCors();

// ─── POST /pixel ─────────────────────────────────────────────────────────────
app.MapPost("/pixel", async (HttpContext ctx) =>
{
    using var reader = new StreamReader(ctx.Request.Body);
    var body = await reader.ReadToEndAsync();
    var req = JsonSerializer.Deserialize<PixelRequest>(body,
        new JsonSerializerOptions { PropertyNameCaseInsensitive = true });

    if (req is null || string.IsNullOrEmpty(req.ImageBase64))
        return Results.BadRequest(new { error = "Missing imageBase64" });

    try
    {
        var bytes = Convert.FromBase64String(req.ImageBase64);
        using var bitmap = SKBitmap.Decode(bytes);
        if (bitmap is null) return Results.Problem("Could not decode image");

        int x = Math.Clamp((int)req.X, 0, bitmap.Width - 1);
        int y = Math.Clamp((int)req.Y, 0, bitmap.Height - 1);

        var color = bitmap.GetPixel(x, y);
        var hex = $"#{color.Red:X2}{color.Green:X2}{color.Blue:X2}";

        return Results.Ok(new { hex, r = color.Red, g = color.Green, b = color.Blue, x, y });
    }
    catch (Exception ex)
    {
        return Results.Problem(ex.Message);
    }
});

// ─── POST /verify ─────────────────────────────────────────────────────────────
app.MapPost("/verify", async (HttpContext ctx) =>
{
    using var reader = new StreamReader(ctx.Request.Body);
    var body = await reader.ReadToEndAsync();
    var req = JsonSerializer.Deserialize<VerifyRequest>(body,
        new JsonSerializerOptions { PropertyNameCaseInsensitive = true });

    if (req is null || string.IsNullOrEmpty(req.ImageBase64) || string.IsNullOrEmpty(req.TargetHex))
        return Results.BadRequest(new { error = "Missing fields" });

    try
    {
        var bytes = Convert.FromBase64String(req.ImageBase64);
        using var bitmap = SKBitmap.Decode(bytes);
        if (bitmap is null) return Results.Problem("Could not decode image");

        var (tr, tg, tb) = HexToRgb(req.TargetHex);
        double bestDelta = double.MaxValue;
        int bestX = 0, bestY = 0;
        string bestHex = req.TargetHex;

        for (int y = 0; y < bitmap.Height; y += 8)
        {
            for (int x = 0; x < bitmap.Width; x += 8)
            {
                var p = bitmap.GetPixel(x, y);
                double delta = Math.Sqrt(
                    Math.Pow(p.Red - tr, 2) +
                    Math.Pow(p.Green - tg, 2) +
                    Math.Pow(p.Blue - tb, 2));

                if (delta < bestDelta)
                {
                    bestDelta = delta;
                    bestX = x;
                    bestY = y;
                    bestHex = $"#{p.Red:X2}{p.Green:X2}{p.Blue:X2}";
                }
            }
        }

        bool found = bestDelta <= (req.Tolerance ?? 30);
        return Results.Ok(new { found, closestHex = bestHex, delta = Math.Round(bestDelta, 2), bestX, bestY });
    }
    catch (Exception ex)
    {
        return Results.Problem(ex.Message);
    }
});

app.Run("http://localhost:5001");

static (int r, int g, int b) HexToRgb(string hex)
{
    hex = hex.TrimStart('#');
    return (
        Convert.ToInt32(hex[..2], 16),
        Convert.ToInt32(hex[2..4], 16),
        Convert.ToInt32(hex[4..6], 16)
    );
}

record PixelRequest(string ImageBase64, double X, double Y);
record VerifyRequest(string ImageBase64, string TargetHex, double? Tolerance);