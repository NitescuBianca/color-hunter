# 🎮 Color Hunter

> Train your eye. Hunt the hex.

A browser-based color memory game where you memorise a hex color, then click the matching pixel in an AI-generated image. Scored by Delta E (perceptual color distance). The game gets progressively harder as you level up — both in color complexity and in visual chaos designed to mess with your memory.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | Vanilla HTML/CSS/JS (single file) |
| Backend | Python 3.11+ · FastAPI · Uvicorn |
| Image generation | Google Gemini Imagen 3 |
| Color scoring | CIE76 Delta E (pure Python) |
| Pixel extraction | C# .NET 10 · ASP.NET Core · SkiaSharp |
| Leaderboard | JSON file (local) |

---

## Setup

### 1. Clone & navigate

```bash
git clone <your-repo>
cd color-hunter
```

### 2. Python backend

```bash
cd src/backend
python3 -m venv venv
source venv/bin/activate          # Mac/Linux
# .\venv\Scripts\Activate.ps1    # Windows

pip install fastapi uvicorn python-multipart python-dotenv \
            google-genai Pillow httpx
```

Add your Gemini API key to `.env`:

```bash
# .env already exists — just make sure it contains:
GEMINI_API_KEY=your_key_here
```

### 3. C# service

```bash
cd src/color-service/ColorService
dotnet add package SkiaSharp
dotnet add package SkiaSharp.NativeAssets.macOS   # Mac only
```

---

## Running

**Terminal 1 — C# pixel service (port 5001):**

```bash
cd src/color-service/ColorService
dotnet run
```

**Terminal 2 — Python backend (port 8000):**

```bash
cd src/backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

**Open in browser:** http://localhost:8000

---

## Game Flow

1. **Home** — pick a starting level (1–5) and hit Start Game
2. **Memorise** — a color circle is shown for 3 seconds with an orange countdown ring. Study it — you won't see it again
3. **Hunt** — an AI-generated image loads. Hover over it to preview the hex of any pixel. Click to lock in your guess
4. **Result** — see your Delta E score, grade, color comparison between target and your pick, and updated total
5. **Level up** — every 2 rounds the difficulty increases automatically, with a full-screen level-up flash and a background transition

---

## UI Features

### Dynamic backgrounds
The background changes character with each level — both the page tint and an animated canvas of floating shapes:

| Level | Tint | Shapes | Speed | Purpose |
|-------|------|--------|-------|---------|
| 1 | Near black | 4 slow circles | Calm | Easy warm-up |
| 2 | Dark green | 8 circles + rects | Gentle | Slight distraction |
| 3 | Dark orange | 16 mixed shapes | Noticeable | Breaks focus |
| 4 | Dark blue | 28 shapes + rings | Fast | Actively distracting |
| 5 | Dark magenta | 48 shapes + blobs | Chaotic | Maximum visual noise |

### Level button hover animations
Each level button has a distinct hover animation that escalates in intensity to hint at what's coming:

| Level | Animation | Feel |
|-------|-----------|------|
| 1 | Soft drop | A tiny gentle bob — calm and friendly |
| 2 | Drop + bounce | A slightly bouncier landing |
| 3 | Strong drop + scale + glow | Lands with impact and a brief orange halo |
| 4 | Earthquake shake | Full left-right shudder, like something's wrong |
| 5 | Full chaos | Violent shake + scale flicker + brightness strobing + radial glow — genuinely unsettling |

### Level-up flash
When you advance to a new level, a large "LEVEL X" text blazes across the screen in orange before the background transitions.

### Fonts
- **Teko** — condensed display font used for the logo, headings, grades, and scores (inspired by Disco Retro's multi-stroke inline style)
- **Chakra Petch** — geometric tech font used for labels, HUD elements, buttons, and hex tags (matches Space Nova's angular character)

### Colour palette
Drawn from the project's design direction:
- `#111110` — near-black base
- `#E8521A` — burnt orange accent
- `#C8FF00` — acid green highlight
- `#F0EDE6` — warm off-white text
- `#1a4a44` — dark teal

---

## Scoring

| Delta E | Grade | Points |
|---------|-------|--------|
| 0 – 2 | PERFECT | 1000 |
| 2 – 5 | GREAT | 750 |
| 5 – 10 | CLOSE | 500 |
| 10 – 20 | OFF | 250 |
| 20+ | MISS | 0 |

---

## API Reference

### Python (port 8000)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/new-round?level=1` | Returns `{hex, r, g, b, level, image_b64}` |
| POST | `/score` | Body: `{target_hex, clicked_hex}` → `{delta_e, grade, points, grade_color}` |
| POST | `/pixel` | Proxies to C# service |
| GET | `/leaderboard` | Top 10 entries |
| POST | `/leaderboard` | Save `{name, score, levels}` |

### C# (port 5001)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/pixel` | `{imageBase64, x, y}` → `{hex, r, g, b, x, y}` |
| POST | `/verify` | `{imageBase64, targetHex, tolerance}` → `{found, closestHex, delta, bestX, bestY}` |

---

## Notes

- Gemini image generation takes 5–15 seconds — a loading spinner covers the wait
- If Gemini is unavailable, the backend falls back to a Pillow-generated gradient image
- The frontend reads pixels via the Canvas API; the C# `/pixel` endpoint is a fallback/verification route
- The `.env` file must never be committed — it is listed in `.gitignore`
- SkiaSharp is used instead of ImageSharp (v3+ requires a paid license)

---

## License

MIT
