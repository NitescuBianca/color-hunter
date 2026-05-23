import json
import os
from datetime import datetime

LEADERBOARD_FILE = os.path.join(os.path.dirname(__file__), "leaderboard.json")


def _load() -> list[dict]:
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _save(data: list[dict]):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_leaderboard(limit: int = 10) -> list[dict]:
    entries = _load()
    entries.sort(key=lambda x: x.get("score", 0), reverse=True)
    return entries[:limit]


def add_entry(name: str, score: int, levels: int) -> dict:
    entries = _load()
    entry = {
        "name": name[:20],  # cap name length
        "score": score,
        "levels": levels,
        "date": datetime.now().strftime("%Y-%m-%d"),
    }
    entries.append(entry)
    entries.sort(key=lambda x: x.get("score", 0), reverse=True)
    _save(entries)
    # Return rank
    rank = next(
        (i + 1 for i, e in enumerate(entries) if e["name"] == name and e["score"] == score),
        len(entries),
    )
    return {"entry": entry, "rank": rank}
