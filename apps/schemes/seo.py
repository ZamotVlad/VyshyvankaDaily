"""Тексти під пошукові запити «схема ... вишиванки» і нитки DMC для сторінок регіонів."""

import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings

# slug -> (родовий відмінок для «Схема ... хрестиком», назва для EN)
PHRASES = {
    "poltavska-oblast": ("полтавської вишиванки", "Poltava"),
    "m-kyiv": ("вишиванки Києва", "Kyiv city"),
    "kyivska-oblast": ("вишиванки Київщини", "Kyiv region"),
    "ternopilska-oblast": ("вишиванки Тернопільщини", "Ternopil"),
    "zaporizka-oblast": ("вишиванки Запоріжжя", "Zaporizhzhia"),
    "ivano-frankivska-oblast": ("вишиванки Івано-Франківщини", "Ivano-Frankivsk"),
    "vinnytska-oblast": ("вишиванки Вінниччини", "Vinnytsia"),
    "volynska-oblast": ("волинської вишиванки", "Volyn"),
    "zakarpatska-oblast": ("закарпатської вишиванки", "Zakarpattia"),
    "kharkivska-oblast": ("харківської вишиванки", "Kharkiv"),
    "dnipropetrovska-oblast": ("вишиванки Дніпропетровщини", "Dnipropetrovsk"),
    "luhanska-oblast": ("вишиванки Луганщини", "Luhansk"),
    "chernihivska-oblast": ("чернігівської вишиванки", "Chernihiv"),
    "odeska-oblast": ("одеської вишиванки", "Odesa"),
    "khmelnytska-oblast": ("хмельницької вишиванки", "Khmelnytskyi"),
    "zhytomyrska-oblast": ("вишиванки Житомирщини", "Zhytomyr"),
    "rivnenska-oblast": ("рівненської вишиванки", "Rivne"),
    "sumska-oblast": ("вишиванки Сумщини", "Sumy"),
    "donetska-oblast": ("вишиванки Донеччини", "Donetsk"),
    "khersonska-oblast": ("херсонської вишиванки", "Kherson"),
    "cherkaska-oblast": ("черкаської вишиванки", "Cherkasy"),
    "mykolaivska-oblast": ("миколаївської вишиванки", "Mykolaiv"),
    "chernivetska-oblast": ("буковинської вишиванки", "Bukovina"),
    "kirovohradska-oblast": ("вишиванки Кіровоградщини", "Kirovohrad"),
    "m-sevastopol": ("вишиванки Севастополя", "Sevastopol"),
    "ar-krym": ("кримської вишиванки", "Crimean"),
    "lvivska-oblast": ("вишиванки Львівщини", "Lviv"),
}


# сусідні області: короткий перелік схем унизу сторінки
NEIGHBOURS = {
    "poltavska-oblast": "sumska kharkivska dnipropetrovska kirovohradska cherkaska chernihivska",
    "m-kyiv": "kyivska cherkaska chernihivska zhytomyrska poltavska",
    "kyivska-oblast": "m-kyiv zhytomyrska vinnytska cherkaska poltavska chernihivska",
    "ternopilska-oblast": "lvivska rivnenska khmelnytska chernivetska ivano-frankivska",
    "zaporizka-oblast": "dnipropetrovska donetska khersonska mykolaivska",
    "ivano-frankivska-oblast": "zakarpatska lvivska ternopilska chernivetska",
    "vinnytska-oblast": "khmelnytska zhytomyrska kyivska cherkaska kirovohradska odeska",
    "volynska-oblast": "rivnenska lvivska zhytomyrska ternopilska",
    "zakarpatska-oblast": "lvivska ivano-frankivska chernivetska ternopilska",
    "kharkivska-oblast": "sumska poltavska dnipropetrovska donetska luhanska",
    "dnipropetrovska-oblast": "poltavska kharkivska donetska zaporizka khersonska kirovohradska",
    "luhanska-oblast": "kharkivska donetska sumska dnipropetrovska",
    "chernihivska-oblast": "kyivska sumska poltavska m-kyiv",
    "odeska-oblast": "mykolaivska kirovohradska vinnytska khersonska",
    "khmelnytska-oblast": "vinnytska ternopilska rivnenska zhytomyrska chernivetska",
    "zhytomyrska-oblast": "rivnenska kyivska vinnytska khmelnytska",
    "rivnenska-oblast": "volynska zhytomyrska khmelnytska ternopilska lvivska",
    "sumska-oblast": "chernihivska poltavska kharkivska kyivska",
    "donetska-oblast": "luhanska kharkivska dnipropetrovska zaporizka",
    "khersonska-oblast": "mykolaivska dnipropetrovska zaporizka ar-krym odeska",
    "cherkaska-oblast": "kyivska poltavska kirovohradska vinnytska",
    "mykolaivska-oblast": "odeska kirovohradska dnipropetrovska khersonska",
    "chernivetska-oblast": "ivano-frankivska ternopilska khmelnytska vinnytska",
    "kirovohradska-oblast": "cherkaska poltavska dnipropetrovska mykolaivska vinnytska",
    "m-sevastopol": "ar-krym khersonska odeska mykolaivska",
    "ar-krym": "m-sevastopol khersonska zaporizka odeska",
    "lvivska-oblast": "volynska rivnenska ternopilska ivano-frankivska zakarpatska",
}

# стаття блогу, яка розповідає про вишивку цього краю
ARTICLES = {
    "ternopilska-oblast": "borshchivska-vyshyvanka",
    "ivano-frankivska-oblast": "hutsulska-vyshyvka",
    "chernivetska-oblast": "bukovynska-vyshyvanka",
    "m-kyiv": "brokarivska-vyshyvka",
    "kyivska-oblast": "brokarivska-vyshyvka",
    "kirovohradska-oblast": "brokarivska-vyshyvka",
    "kharkivska-oblast": "derevo-zhyttia",
    "sumska-oblast": "derevo-zhyttia",
}

PART_NAMES = {
    "uk": {"pazukha": "пазуха", "ustavka": "уставка рукава", "cuff": "манжет"},
    "en": {"pazukha": "front panel", "ustavka": "sleeve insert", "cuff": "cuff"},
}


@lru_cache
def region_texts():
    """Тексти сторінок схем: факти - з опису регіону, поради - про роботу зі схемою."""
    return json.loads((Path(__file__).parent / "data/regions.json").read_text(encoding="utf-8"))


def neighbours(slug):
    out = []
    for name in NEIGHBOURS.get(slug, "").split():
        out.append(name if name in PHRASES else f"{name}-oblast")
    return out


def summary_text(summary, lang):
    """Речення про найменшу й найбільшу частину: рахується з самої схеми."""
    if len(summary) < 2:
        return ""
    names = PART_NAMES["en" if lang == "en" else "uk"]
    small = min(summary, key=lambda p: p["stitches"])
    big = max(summary, key=lambda p: p["stitches"])
    threads = len({n for p in summary for n, _name in p["threads"]})
    if small["stitches"] == big["stitches"]:
        small, big = summary[-1], summary[0]
    if lang == "en":
        return (
            f"The quickest part is the {names[small['key']]} with {small['stitches']} crosses, "
            f"the largest is the {names[big['key']]} with {big['stitches']}. "
            f"All parts together take {threads} thread colours."
        )
    return (
        f"Найшвидше вишити частину «{names[small['key']]}» (хрестиків: {small['stitches']}), "
        f"найбільша - «{names[big['key']]}» (хрестиків: {big['stitches']}). "
        f"Кольорів ниток на всі частини разом: {threads}."
    )


def seo_texts(region, lang):
    uk, en = PHRASES.get(region.slug, (f"вишиванки: {region.name}", region.name))
    if lang == "en":
        return {
            "h1": f"{en} vyshyvanka cross-stitch pattern",
            "title": f"{en} vyshyvanka cross-stitch pattern, free PDF",
            "description": (
                f"Free {en} vyshyvanka cross-stitch pattern: a regional ornament with DMC "
                "threads, skein counts, fabric size and a printable PDF. No sign-up."
            ),
            "h2": f"{en} vyshyvanka pattern: parts and threads",
        }
    return {
        "h1": f"Схема {uk} для вишивки хрестиком",
        "title": f"Схема {uk} хрестиком - безкоштовно",
        "description": (
            f"Безкоштовна схема {uk} для вишивки хрестиком: орнамент регіону, "
            "нитки DMC, мотки, розмір на канві й PDF."
        ),
        "h2": f"Схема {uk}: частини й нитки",
    }


@lru_cache
def _dmc():
    rows = json.loads((Path(settings.BASE_DIR) / "static/schemes/dmc.json").read_text())
    return [(n, name, tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))) for n, name, h in rows]


def nearest_dmc(hex_color):
    """Те саме зважене RGB, що й у schemes.js: темне - до 310."""
    rgb = tuple(int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    if (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255 < 0.13:
        return next(row[:2] for row in _dmc() if row[0] == "310")

    def dist(row):
        r, g, b = row[2]
        return 2 * (r - rgb[0]) ** 2 + 4 * (g - rgb[1]) ** 2 + 3 * (b - rgb[2]) ** 2

    return min(_dmc(), key=dist)[:2]


def parts_summary(parts):
    """Для тексту сторінки: розмір кожної частини й нитки DMC."""
    out = []
    for key, p in parts.items():
        used = sorted({k for _r, _c, k in p["cells"]})
        threads = []
        for k in used:
            t = nearest_dmc(p["palette"][k])
            if t not in threads:
                threads.append(t)
        out.append(
            {
                "key": key,
                "w": p["w"],
                "h": p["h"],
                "stitches": len(p["cells"]),
                "cm_w": round(p["w"] / 14 * 2.54, 1),
                "cm_h": round(p["h"] / 14 * 2.54, 1),
                "threads": threads,
            }
        )
    return out
