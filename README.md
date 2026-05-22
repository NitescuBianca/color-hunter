# 🎨 Color Hunter

A browser-based color memory game powered by AI-generated images and Delta E color science.

## How to Play

1. Choose a difficulty level (1–5)
2. Memorise the target color shown for 3 seconds
3. An AI-generated image loads — hover to preview pixel colors as hex
4. Click the spot in the image that best matches your color
5. Get scored instantly with Delta E color science

## Scoring

| Grade   | Delta E | Points |
|---------|---------|--------|
| PERFECT | 0–2     | 1000   |
| GREAT   | 2–5     | 750    |
| CLOSE   | 5–10    | 500    |
| OFF     | 10–20   | 250    |
| MISS    | 20+     | 0      |

Levels auto-increase every 2 rounds.

## Tech Stack

- **Frontend** — Vanilla HTML/CSS/JS, Canvas API for pixel picking
- **Backend** — Python (FastAPI), Google Gemini Imagen 3 for image generation
- **Color science** — Delta E via `colormath`
- **Pixel service** — C# .NET 10 (SixLabors.ImageSharp)
- **Leaderboard** — JSON file (local)

## Running the Game

### Prerequisites

- Python 3.11+
- .NET 10 SDK
- A Gemini API key → [Get one here](https://aistudio.google.com/)

### Step 1 — Add your API key

src/backend/.env
GEMINI_API_KEY=your_key_here

### Step 2 — Start the C# pixel service (port 5001)

```bash
cd src/color-service/ColorService
dotnet run
```

### Step 3 — Start the Python backend (port 8000)

```bash
cd src/backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

### Step 4 — Open the game

Navigate to [http://localhost:8000](http://localhost:8000)

## API Reference

### Python (port 8000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/new-round?level=1` | Generate color + AI image |
| POST | `/score` | Calculate Delta E score |
| POST | `/pixel` | Proxy to C# pixel service |
| GET | `/leaderboard` | Fetch top 10 scores |
| POST | `/leaderboard` | Save a score |

### C# (port 5001)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/pixel` | Extract hex at x,y from image |
| POST | `/verify` | Find closest match to a target hex |

## Project Structure
color-hunter/
├── src/
│   ├── backend/
│   │   ├── main.py           # FastAPI app + endpoints
│   │   ├── color_math.py     # Delta E, scoring, hex utils
│   │   ├── image_gen.py      # Gemini Imagen 3 integration
│   │   ├── leaderboard.py    # JSON leaderboard
│   │   ├── .env              # API key (never commit)
│   │   └── static/
│   │       └── index.html    # Full game UI
│   └── color-service/
│       └── ColorService/
│           ├── Program.cs    # C# pixel API
│           └── ColorService.csproj
└── README.md
## Notes

- Image generation takes 5–15 seconds (Gemini Imagen 3) — a loading spinner covers this
- The `.env` file is excluded from git — never commit your API key
- Built and tested on macOS with .NET 10 and Python 3.11