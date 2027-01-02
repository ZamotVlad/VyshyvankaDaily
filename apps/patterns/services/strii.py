"""Сторінка /strii/poltavskyi/: інтерактивний стрій. Дані - data/strii.json."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse

from apps.patterns.services.photos import image_path, photos

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "strii.json"
ROOT = "strii/poltavskyi-strii"
FIGURE_WIDTHS = (520, 760, 1024)
WIDTH, HEIGHT = 1024, 1536


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def figure_path(width=WIDTH):
    return f"{ROOT}-{width}.webp"


def detail_path(item_id):
    return f"{ROOT}-{item_id}.webp"


def _article(kind, slug, text):
    if kind == "region":
        return {
            "url": reverse("patterns:region_detail", args=[slug]),
            "label": text["article_region"],
        }
    key = {
        "plakhta": "article_plakhta",
        "ukrainskyi-natsionalnyi-odiah": "article_odiah",
        "ukrainski-prykrasy": "article_prykrasy",
        "ukrainska-khustka": "article_khustka",
    }[slug]
    return {"url": reverse("blog:detail", args=[slug]), "label": text[key]}


def _photo(slug, lang):
    p = next(p for p in photos() if p["slug"] == slug)
    return {
        "src": static(image_path(slug)),
        "w": p["w"],
        "h": p["h"],
        "name": p[lang]["name"],
        "date": p[lang]["date"],
        "author": p["author"],
        "license": p["license"],
        "license_url": p["license_url"],
        "source_url": p["source_url"],
    }


def items(lang):
    text = data()[lang]
    rows = []
    for number, raw in enumerate(data()["items"], 1):
        x, y = raw["dot"]
        rows.append(
            {
                **raw[lang],
                "id": raw["id"],
                "number": number,
                "path": raw["path"],
                "left": f"{x / WIDTH * 100:.2f}",
                "top": f"{y / HEIGHT * 100:.2f}",
                "img": static(detail_path(raw["id"])),
                "w": raw["size"][0],
                "h": raw["size"][1],
                "museum": [{**m, "title": m[lang]} for m in raw["museum"]],
                "article": _article(*raw["article"], text),
                "photo": _photo(raw["photo"], lang) if raw["photo"] else None,
                "question": text["questions"][raw["id"]],
            }
        )
    return rows


def _link(row, lang):
    return {**row, "title": row[lang]}


def build_strii_page(lang):
    text = data()[lang]
    rows = items(lang)
    return {
        "t": text,
        "items": rows,
        "warm": [(h, p, [_link(m, lang) for m in links]) for h, p, links in text["warm"]],
        "men_link": _link(text["men_link"], lang),
        "set_link": _link(text["set_link"], lang),
        "figure": static(figure_path()),
        "srcset": ", ".join(f"{static(figure_path(w))} {w}w" for w in FIGURE_WIDTHS),
        "init": {
            "items": [{k: r[k] for k in ("id", "name", "question")} for r in rows],
            "t": text["js"],
        },
    }
