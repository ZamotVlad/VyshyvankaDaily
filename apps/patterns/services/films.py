"""Сторінка /films/: вишиті фільми, тексти й історія пісень. Дані - data/films.json."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "films.json"
SIZES = (640, 1280)


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def clock(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


def frame_path(key, n, width):
    return f"films/{key}-{n}-{width}.webp"


def _frame(key, n):
    small, big = (static(frame_path(key, n, w)) for w in SIZES)
    return {"big": big, "srcset": f"{small} 640w, {big} 1280w"}


def films(lang):
    result = []
    for raw in data()["films"]:
        text = data()[lang][raw["key"]]
        original = data()["originals"][raw["key"]]
        rows = [
            {"sec": sec, "time": clock(sec), "text": line, **_frame(raw["key"], i)}
            for i, (sec, line) in enumerate(zip(raw["starts"], text["lines"], strict=True), 1)
        ]
        result.append(
            {
                **raw,
                **text,
                "time": clock(raw["sec"]),
                "poster": _frame(raw["key"], 0),
                "rows": rows,
                "original": original,
                "url": f"https://www.youtube.com/watch?v={raw['yt']}",
            }
        )
    return result


def build_films_page(lang):
    text = data()[lang]
    pair = [
        {"src": static(f"films/{name}.webp"), "alt": alt, "bold": bold, "text": about}
        for name, alt, bold, about in text["pair"]
    ]
    return {"t": text, "films": films(lang), "pair": pair}
