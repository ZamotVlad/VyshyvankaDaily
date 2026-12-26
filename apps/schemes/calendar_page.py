"""Сторінка /calendar/: календар на рік з українськими святами."""

import json
from datetime import date
from functools import cache
from pathlib import Path

from django.conf import settings
from django.templatetags.static import static

DATA_FILE = Path(__file__).resolve().parent / "data" / "calendar.json"
ROOT = "calendar/"
SIZE = (1241, 1755)  # картинка сторінки А4, пікселі
KINDS = {"state": ("state",), "church": ("church", "west"), "day": ("day",)}


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def page_path(lang, slug, suffix=".jpg"):
    return f"{ROOT}{data()[lang]['files']['month']}{slug}{suffix}"


def _image(lang, slug, alt, name, jpg=True):
    thumb = static(page_path(lang, slug, "-480.webp"))
    return {
        "slug": slug,
        "name": name,
        "alt": alt,
        "thumb": thumb,
        "big": static(page_path(lang, slug, "-800.webp")),
        "small": static(page_path(lang, slug, "-240.webp")),
        "file": static(page_path(lang, slug)) if jpg else "",
    }


def months(lang):
    text = data()[lang]
    year = data()["year"]
    result = []
    for i, slug in enumerate(text["files"]["slugs"]):
        name = text["months"][i]
        shown = name if lang == "en" else name.lower()
        page = _image(
            lang, slug, text["month_alt"].format(month=shown, scene=text["scenes"][i]), name
        )
        page["open"] = text["open"].format(month=shown)
        page["title"] = f"{name} {year}"
        page["scene"] = text["scenes"][i]
        page["find"] = text["find"][i]
        page["link"] = text["links"].get(str(i + 1))
        result.append(page)
    return result


def cover(lang):
    return _image(lang, "cover", data()[lang]["cover_alt"], data()[lang]["h1"], jpg=False)


def year_sheet(lang):
    return _image(lang, "year", data()[lang]["dl_one"], data()[lang]["dl_one"], jpg=False)


def pdf(lang, kind):
    """Адреса, підпис із розміром і ім'я файла PDF."""
    text = data()[lang]
    name = text["files"][kind]
    size = (settings.BASE_DIR / "static" / ROOT / name).stat().st_size / 1024 / 1024
    mb = f"{size:.1f}".removesuffix(".0")
    if lang == "uk":
        mb = mb.replace(".", ",")
    return {
        "url": static(ROOT + name),
        "name": name,
        "label": text[f"dl_{kind}"],
        "note": text[f"dl_{kind}_note"].format(mb=mb),
    }


def holidays(lang, group):
    """Рядки таблиці свят: (ISO-дата, дата словами, день тижня, назва)."""
    text = data()[lang]
    rows = []
    for month, day, kind, name, _short in text["days"]:
        if kind in KINDS[group]:
            when = date(data()["year"], month, day)
            words = f"{day} {text['months_gen'][month - 1]}"
            rows.append((when.isoformat(), words, text["week_long"][when.weekday()], name))
    return rows
