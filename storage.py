from datetime import datetime
import json
from pathlib import Path

DATA_FILE = Path("stats.json")


def load_stats() -> dict:
    """Wczytuje statystyki z pliku JSON lub tworzy strukturę startową."""
    if not DATA_FILE.exists():
        return {"total_chests": 0, "sessions": []}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return {"total_chests": 0, "sessions": []}


def save_session(chests_opened: int, duration_seconds: float) -> dict:
    """Dopisuje zakończoną (lub trwającą) sesję do pliku stats.json i aktualizuje sumę."""
    if chests_opened == 0:
        return load_stats()

    data = load_stats()
    duration_minutes = round(duration_seconds / 60, 2)
    chests_per_min = (
        round(chests_opened / duration_minutes, 2) if duration_minutes > 0 else 0
    )

    session_record = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "duration_minutes": duration_minutes,
        "chests_opened": chests_opened,
        "chests_per_minute": chests_per_min,
    }

    data["total_chests"] += chests_opened
    data["sessions"].append(session_record)

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return data