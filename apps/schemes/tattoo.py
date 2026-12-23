"""Сторінка /tattoo/: ескізи тату у стилі української вишивки."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static

DATA_FILE = Path(__file__).resolve().parent / "data" / "tattoo.json"
ROOT = "tattoo/tatu-vyshyvanka-"
CROSS_MM = 2  # менший хрестик з роками зливається

# файл: (групи, ширина, висота, прев'ю, клітинка хрестика, місце для приміряння)
SKETCHES = {
    "misiats": ("arm", 760, 1000, (486, 640), 20, "forearm"),
    "kulbaba": ("arm plant", 900, 1150, (501, 640), 24, "forearm"),
    "zmiia": ("arm animal", 620, 1150, (345, 640), 17, "forearm"),
    "lastivka": ("animal small", 1100, 900, (640, 524), 17, "shoulder"),
    "br-romby": ("band", 1600, 280, (1000, 175), 20, "wrist"),
    "sirnyk": ("small", 520, 1100, (303, 640), 18, "forearm"),
    "mak": ("arm plant", 700, 1150, (390, 640), 18, "forearm"),
    "kit": ("animal small", 720, 1000, (461, 640), 18, "forearm"),
    "metelyk": ("animal", 1000, 860, (640, 550), 20, "shoulder"),
    "br-nytka": ("band small", 1600, 190, (1000, 119), 0, "wrist"),
    "derevo": ("arm plant", 620, 1500, (265, 640), 20, "forearm"),
    "hory": ("arm", 1100, 900, (640, 524), 20, "shoulder"),
    "soniakh": ("arm plant", 900, 1150, (501, 640), 18, "forearm"),
    "sertse": ("small", 900, 900, (640, 640), 22, "forearm"),
    "br-khmil": ("band plant", 1600, 400, (1000, 250), 17, "wrist"),
    "pero": ("arm", 560, 1200, (299, 640), 17, "forearm"),
    "planeta": ("small", 1100, 820, (640, 477), 17, "shoulder"),
    "bdzhola": ("animal", 860, 900, (612, 640), 19, "shoulder"),
    "kolosok": ("arm plant small", 560, 1200, (299, 640), 17, "forearm"),
    "br-rozsyp": ("band", 1600, 380, (1000, 238), 20, "wrist"),
    "chaika": ("animal", 1000, 860, (640, 550), 18, "shoulder"),
    "viz": ("small", 1150, 760, (640, 423), 17, "shoulder"),
    "kyt": ("animal", 1150, 760, (640, 423), 17, "shoulder"),
    "br-hory": ("band", 1600, 250, (1000, 156), 20, "wrist"),
    "litera": ("small", 700, 900, (498, 640), 30, "forearm"),
    "romb-rozsyp": ("arm", 1150, 820, (640, 456), 20, "shoulder"),
    "puls": ("small", 1300, 460, (1000, 354), 20, "shoulder"),
    "br-khvylia": ("band", 1600, 300, (1000, 188), 19, "wrist"),
}


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def min_cm(width, height, cell, band=False):
    """Найменша довша сторона (у браслета - висота), за якої хрестик має CROSS_MM."""
    if band:
        return -(-height * CROSS_MM // cell) / 10 if cell else 0.6
    return max(3, -(-max(width, height) * CROSS_MM // (cell * 10)))


def svg_path(slug):
    return f"{ROOT}{slug}.svg"


def thumb_path(slug):
    return f"{ROOT}{slug}.webp"


def sketches(lang):
    text = data()[lang]
    items = []
    for slug, (groups, width, height, thumb, cell, place) in SKETCHES.items():
        name, about = text["sketches"][slug]
        band = "band" in groups.split()
        size = min_cm(width, height, cell, band)
        items.append(
            {
                "slug": slug,
                "groups": groups,
                "band": band,
                "name": name,
                "alt": f"{text['alt']}: {about}",
                "about": about,
                "svg": static(svg_path(slug)),
                "thumb": static(thumb_path(slug)),
                "tw": thumb[0],
                "th": thumb[1],
                "w": width,
                "h": height,
                "min": size,
                "place": place,
                # браслет обходить руку колом, тому важить лише його висота
                "label": text["band_from"].format(mm=round(size * 10))
                if band
                else text["from"].format(cm=size),
            }
        )
    return items
