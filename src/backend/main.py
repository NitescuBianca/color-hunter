import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import httpx

load_dotenv()

from color_math import random_hex, hex_to_rgb, delta_e, score_from_delta_e
from image_gen import generate_image
from leaderboard import get_leaderboard, add_entry

app = FastAPI(title="Color Hunter API")

# ---------- Models ----------

class ScoreRequest(BaseModel):
    target_hex: str
    clicked_hex: str


class PixelRequest(BaseModel):
    imageBase64: str
    x: float
    y: float


class LeaderboardEntry(BaseModel):
    name: str
    score: int
    levels: int


# ---------- Game Endpoints ----------

@app.get("/new-round")
async def new_round(level: int = 1):
    """Generate a new round: random color + AI image."""
    if level < 1 or level > 5:
        level = 1
    hex_color = random_hex(level)
    r, g, b = hex_to_rgb(hex_color)
    image_b64 = generate_image(hex_color, level)
    return {
        "hex": hex_color,
        "r": r,
        "g": g,
        "b": b,
        "level": level,
        "image_b64": image_b64,
    }


@app.post("/score")
async def score(req: ScoreRequest):
    """Calculate Delta E score between target and clicked color."""
    try:
        de = delta_e(req.target_hex, req.clicked_hex)
        grade, points, grade_color = score_from_delta_e(de)
        return {
            "delta_e": round(de, 2),
            "grade": grade,
            "points": points,
            "grade_color": grade_color,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/pixel")
async def pixel(req: PixelRequest):
    """Proxy pixel extraction to the C# service."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(
                "http://localhost:5001/pixel",
                json={"imageBase64": req.imageBase64, "x": req.x, "y": req.y},
            )
            return resp.json()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"C# service unavailable: {e}")


# ---------- Leaderboard Endpoints ----------

@app.get("/leaderboard")
async def leaderboard_get():
    return get_leaderboard()


@app.post("/leaderboard")
async def leaderboard_post(entry: LeaderboardEntry):
    result = add_entry(entry.name, entry.score, entry.levels)
    return result


# ---------- Static Files ----------

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
