"""Сторінка /schemes/fony/: фони, рамки й PNG. Картинки малює tools/fony/export.py."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static

DATA_FILE = Path(__file__).resolve().parent / "data" / "fony.json"
ROOT = "schemes/fony/"
SIZE = {"d": "1920x1080", "p": "1080x2340"}
THUMB = {"d": (800, 450), "p": (400, 867)}

# (назва файлу, розділ, формати); перший формат показуємо в галереї
FONY = [
    ("leleka", "kra", "dp"),
    ("vinok", "min", "pd"),
    ("mlyn", "kra", "dp"),
    ("kit", "kra", "pd"),
    ("sorochka-chernivetska", "tel", "p"),
    ("khata", "kra", "dp"),
    ("pysanka", "min", "pd"),
    ("chervone", "uz", "dp"),
    ("trembita", "kra", "dp"),
    ("nytka", "min", "dp"),
    ("sorochka-ternopilska", "tel", "p"),
    ("tserkva", "kra", "pd"),
    ("leleky", "kra", "dp"),
    ("rozy", "uz", "pd"),
    ("karpaty", "kra", "dp"),
    ("odyn", "min", "pd"),
    ("sorochka-ivano", "tel", "p"),
    ("lebedi", "kra", "dp"),
    ("zirka", "min", "dp"),
    ("soniakhy", "kra", "dp"),
    ("derevo", "min", "p"),
    ("syne", "uz", "pd"),
    ("maky", "kra", "dp"),
    ("sorochka-volynska", "tel", "p"),
    ("chornobile", "uz", "dp"),
    ("nich", "kra", "pd"),
    ("ptashka", "min", "dp"),
    ("ruzha", "min", "p"),
    ("pshenytsia", "kra", "dp"),
    ("zelene", "uz", "pd"),
    ("sorochka-rivnenska", "tel", "p"),
    ("bile", "uz", "dp"),
    ("pivnyk", "min", "pd"),
    ("kavun", "min", "dp"),
    ("sorochka-zakarpatska", "tel", "p"),
    ("lystia", "uz", "p"),
    ("maky-uzir", "uz", "dp"),
    ("romb", "min", "pd"),
    ("hilka", "min", "p"),
    ("sorochka-poltavska", "tel", "p"),
    ("prez-1", "prez", "d"),
    ("prez-8", "prez", "d"),
    ("prez-3", "prez", "d"),
    ("prez-5", "prez", "d"),
    ("prez-2", "prez", "d"),
    ("prez-6", "prez", "d"),
    ("prez-7", "prez", "d"),
    ("prez-4", "prez", "d"),
]
# рамка -> альбомна; спершу вертикальні, потім альбомні
RAMKY = {1: False, 5: False, 3: False, 7: False, 2: True, 4: True, 6: True, 8: True}
SOROCHKY = {
    "z-troiandamy": "chernivetska-oblast",
    "chorna": "ternopilska-oblast",
    "karpatska": "ivano-frankivska-oblast",
    "volynska": "volynska-oblast",
    "chervona": "rivnenska-oblast",
    "zakarpatska": "zakarpatska-oblast",
    "bila": "poltavska-oblast",
}
MOTYVY = [
    "leleka",
    "vinok",
    "pysanka",
    "kit",
    "ruzha",
    "leleka-letyt",
    "vosmykutna-zirka",
    "ptashka",
    "kavun",
    "derevo-zhyttia",
    "pivnyk",
    "mak",
    "hilka-ruzhi",
    "soniashnyk",
    "ptashky-bilia-kvitky",
    "kolosok",
    "romb-iz-rizhkamy",
    "vazon",
    "romb-iz-khrestykom",
    "vynohrad",
]


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def fon_path(slug, fmt):
    return f"{ROOT}fon-z-vyshyvkoiu-{slug}-{SIZE[fmt]}.jpg"


def thumb_path(slug, fmt):
    return f"{ROOT}fon-z-vyshyvkoiu-{slug}-{fmt}-{THUMB[fmt][0]}.webp"


def _format(slug, fmt):
    width, height = THUMB[fmt]
    return {
        "key": fmt,
        "file": static(fon_path(slug, fmt)),
        "name": fon_path(slug, fmt).rsplit("/", 1)[1],
        "thumb": static(thumb_path(slug, fmt)),
        "w": width,
        "h": height,
    }


def fony(lang):
    text = data()[lang]
    items = []
    for slug, group, formats in FONY:
        name, about = text["fony"][slug]
        ready = {fmt: _format(slug, fmt) for fmt in formats}
        items.append(
            {
                "slug": slug,
                "group": group,
                "name": name,
                "alt": about,
                "main": ready[formats[0]],
                "d": ready.get("d"),
                "p": ready.get("p"),
            }
        )
    return items


def png_paths():
    """Усі PNG: (файл, ширина прев'ю)."""
    return (
        [(f"{ROOT}ramka-z-vyshyvkoiu-{n}-a4", 700) for n in RAMKY]
        + [(f"{ROOT}vyshyvanka-{s}", 400) for s in SOROCHKY]
        + [(f"{ROOT}vyshyvka-{s}", 400) for s in MOTYVY]
    )


def _png(path, width, alt, **extra):
    return {
        "file": static(f"{path}.png"),
        "name": f"{path.rsplit('/', 1)[1]}.png",
        "thumb": static(f"{path}-{width}.webp"),
        "alt": alt,
        **extra,
    }


def ramky(lang):
    names = data()[lang]["ramky"]
    return [
        _png(
            f"{ROOT}ramka-z-vyshyvkoiu-{n}-a4",
            700,
            names[str(n)],
            w=700 if wide else 495,
            h=495 if wide else 700,
        )
        for n, wide in RAMKY.items()
    ]


def pngs(lang):
    text = data()[lang]
    return [
        _png(f"{ROOT}vyshyvanka-{s}", 400, text["sorochky"][s], region=region)
        for s, region in SOROCHKY.items()
    ] + [_png(f"{ROOT}vyshyvka-{s}", 400, text["motyvy"][s]) for s in MOTYVY]


def card_path(slug, lang):
    return f"{ROOT}lystivka-{slug}-{lang}"


def cards(lang):
    """Листівки: текст на картинці й в alt - з fony.json, малює tools/fony/cards.cjs."""
    text = data()[lang]["lystivky"]
    quote = "«{}»" if lang == "uk" else '"{}"'
    items = []
    for slug, (lines, author) in text["items"].items():
        phrase = quote.format(" ".join(lines).replace('"', "'"))
        alt = f"{text['card']}: {phrase}" + (f", {author}" if author else "")
        path = card_path(slug, lang)
        items.append(
            {
                "file": static(f"{path}.jpg"),
                "name": f"{path.rsplit('/', 1)[1]}.jpg",
                "thumb": static(f"{path}-480.webp"),
                "alt": alt,
            }
        )
    return items


STICKERS_URL = "https://t.me/addstickers/KhrestykVyshyvankaDaily"


def stickers(lang):
    return [
        {"src": static(f"schemes/stikery/kit-khrestyk-{slug}.webp"), "alt": alt}
        for slug, alt in data()[lang]["stikery"]["alts"]
    ]
