"""Сторінка /photos/: старовинні вишиванки на фото. Дані - data/photos.json."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse

from apps.patterns.models import Region

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "photos.json"
UNKNOWN = "Автор невідомий"
# Автори кирилицею -> англійська версія
AUTHORS_EN = {
    UNKNOWN: "Unknown author",
    "Суспільне Тернопіль": "Suspilne Ternopil",
    "Навка": "Navka",
    "Інна Машурова": "Inna Mashurova",
    "Володимир Висоцький": "Volodymyr Vysotskyi",
    "Юліан Дуткевич": "Julian Dutkiewicz",
    "Етнографічний музей у Кракові": "Ethnographic Museum in Kraków",
    "Фотосалон В. Едера та І. Шуліславського": "Studio of W. Eder and I. Szulisławski",
}
ORGANISATIONS = {
    "Суспільне Тернопіль",
    "Етнографічний музей у Кракові",
    "Фотосалон В. Едера та І. Шуліславського",
}


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def photos():
    return data()["photos"]


def image_path(slug, small=False):
    return f"photos/starovynna-vyshyvanka-{slug}{'-s' if small else ''}.webp"


def _photo(raw, lang, text):
    own = raw[lang]
    author = AUTHORS_EN.get(raw["author"], raw["author"]) if lang == "en" else raw["author"]
    where = ", ".join(filter(None, (own["place"], own["date"])))
    return {
        **{k: raw[k] for k in ("slug", "w", "h", "sw", "sh", "regions", "color", "year")},
        **{k: raw[k] for k in ("source_url", "license_url")},
        **own,
        "author": author,
        "org": raw["author"] in ORGANISATIONS,
        "unknown": AUTHORS_EN[UNKNOWN] if lang == "en" else UNKNOWN,
        "license_name": text["pd"] if raw["license"] == "PD" else raw["license"],
        "where": where,
        "alt": f"{own['name']}, {where}",
        "image": static(image_path(raw["slug"])),
        "thumb": static(image_path(raw["slug"], small=True)),
        "ratio": f"{raw['sw'] / raw['sh']:.3f}",
        "region_list": " ".join(raw["regions"]),
    }


def build_photos_page(lang):
    text = data()[lang]
    items = [_photo(p, lang, text) for p in photos()]
    by_slug = {p["slug"]: p for p in items}
    shirts = [p for p in items if p["color"] != "people"]
    used = {slug for p in items for slug in p["regions"]}
    regions = list(Region.objects.filter(slug__in=used).order_by("name"))
    for photo in items:
        region = next((r for r in regions if r.slug in photo["regions"]), None)
        photo["links"] = (
            [
                [reverse("schemes:region", args=[region.slug]), text["scheme"]],
                [reverse("patterns:region_detail", args=[region.slug]), text["region_link"]],
            ]
            if region
            else []
        )
    keys = (
        "slug",
        "w",
        "h",
        "sw",
        "sh",
        "year",
        "name",
        "where",
        "look",
        "tech",
        "museum",
        "author",
    )
    keys += ("license_name", "license_url", "source_url", "image", "thumb", "alt", "links")
    return {
        "t": text,
        "photos": items,
        "shirts": shirts,
        "hero": [
            by_slug[s]
            for s in (
                "mezhyrichi-chervona-sorochka",
                "zastavnivshchyna-bukovynska-sorochka",
                "myrhorodshchyna-bila-sorochka",
                "serafyntsi-pokutska-sorochka",
                "olenivka-sorochka-z-troiandamy",
            )
        ],
        "parts": [(part, about, by_slug[slug]) for part, about, slug in text["parts"]],
        "pair": [by_slug["myrhorodshchyna-bila-sorochka"], by_slug["borshchiv-rukav-vovna"]],
        "regions": regions,
        "init": [{k: p[k] for k in keys} for p in items],
    }
