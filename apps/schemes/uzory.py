"""Бібліотека узорів /schemes/uzory/: мотиви генератора і нові прості орнаменти."""

import json
from functools import cache
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse

from apps.core.templatetags.assets_tags import srcset
from apps.patterns.services.gen2 import motifs as M
from apps.patterns.services.gen2.grid import (
    BIG,
    Canvas,
    Pattern,
    b_chain,
    b_kryv,
    b_line,
    b_teeth,
    from_rows,
    stack,
)

from .seo import nearest_dmc

DATA_FILE = Path(__file__).resolve().parent / "data" / "uzory.json"
KEYS = {"r": 0, "k": 1, "y": 2, "g": 3, "G": 4, "d": 5, "l": 6}

# Індекси: 0 основний, 1 контур, 2 золотий, 3-4 листя, 5 темний, 6 світлий
PALETTES = {
    "red": ["#B3261E", "#231C18", "#C9A227", "#2E6B3A", "#1E5128", "#7D0F18", "#D9444C"],
    "redblue": ["#B3261E", "#1F3F77", "#E0AE34", "#3F6FA8", "#1F3F77", "#7D0F18", "#D9444C"],
    "blue": ["#1F4E8C", "#16233A", "#C9A227", "#5E8FC2", "#2F5F99", "#16233A", "#8FB3DA"],
    "white": ["#FFFFFF", "#E6DED0", "#F6F1E7", "#F1EADD", "#E6DED0", "#E6DED0", "#FFFFFF"],
}

FLOWER = "....r.... ...rlr... .g.rlr.g. .ggrkrgg. rrrkykrrr .ggrkrgg. .g.rlr.g. ...rlr... ....r...."
KHREST = "....r.... ...rrr... ....r.... .r..k..r. rrrkykrrr .r..k..r. ....r.... ...rrr... ....r...."
TINY = "..k.. .kyk. kyryk .kyk. ..k.."
RIZHKY = (
    ".rrr...rrr. r...r.r...r r.r.r.r.r.r rr..r.r..rr "
    "....rrr.... .....k..... ....kyk.... .....k....."
)
POPPY = (
    "....rrr.... ..rrrrrrr.. .rrrlrlrrr. rrrrkkkrrrr rrlkkykklrr rrrkyyykrrr rrlkkykklrr "
    "rrrrkkkrrrr .rrrlrlrrr. ..rrrrrrr.. ....rrr...."
)
SUNFLOWER = (
    "......y...... ...y..y..y... ....y.y.y.... .y..yyyyy..y. ..yyykkkyyy.. ...ykkrkky... "
    "yyyykrkrkyyyy ...ykkrkky... ..yyykkkyyy.. .y..yyyyy..y. ....y.y.y.... ...y..y..y... "
    "......y......"
)
BIRD = (
    "..........rrr.... .........rrkrr... .........rrrrryy. rr.......rrrrr... rrr.....rrrrr.... "
    ".rrrr..rrrrrrr... ..rrrrrrgggrrr... ...rrrrgggggrr... ....rrrrgggrr.... .....rrrrrrr..... "
    ".......k.k....... ......kk.kk......"
)
ROOSTER = (
    "...........r.r... ...........rrrr.. ..kk.......kkkk.. .kkkk......kykkyy kkrrkk.....kkkk.. "
    "krrrrkk...kkkrr.. kr..rrkk.kkkkkr.. r...rrkkkkkkkk... ....r.kkkgggkk... ......kkgggkkk... "
    "......kkkggkk.... .......kkkkk..... ........y.y...... .......yy.yy....."
)


def _rows(text):
    return from_rows(text.split(), KEYS)


def _band(fn, w, h):
    return Pattern(lambda r, c: fn(r, c + BIG), w, h)


def repeat(m, gap, n):
    step = m.w + gap
    return Pattern(lambda r, c: m(r, c % step) if c % step < m.w else None, n * step - gap, m.h)


def _alternate(a, b, gap, n):
    h, step = max(a.h, b.h), a.w + b.w + 2 * gap

    def fn(r, c):
        x = c % step
        if x < a.w:
            return a(r - (h - a.h) // 2, x)
        x -= a.w + gap
        return b(r - (h - b.h) // 2, x) if 0 <= x < b.w else None

    return Pattern(fn, n * step + a.w, h)


def _cross5(cv, y, x, k=0, mid=2):
    for dy, dx in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        cv.put(y + dy, x + dx, k)
    cv.put(y, x, mid)


def _star8(k=5):
    """Восьмикутна зірка з восьми ромбів."""
    n = 2 * k
    cv = Canvas(2 * n + 1, 2 * n + 1)
    for x in range(1, k + 1):
        for y in range(x + 1, x + k + 1):
            edge = y in (x + 1, x + k) or x in (1, k)
            for sy in (-1, 1):
                for sx in (-1, 1):
                    cv.put(n + sy * y, n + sx * x, 0 if edge else 2)
                    cv.put(n + sy * x, n + sx * y, 0 if edge else 2)
    for i in range(-n + 1, n):
        if i % 2 == 0:
            cv.put(n, n + i, 1)
            cv.put(n + i, n, 1)
    return cv.pattern()


def _kalyna():
    cv = Canvas(23, 25)
    for s in (-1, 1):
        cv.leaf(8, 11 + s, -0.75, s, 11, 3.0, 3, 4)
    cv.line(1, 11, 9, 11, 1)
    for n, row in ((4, 9), (5, 12), (4, 15), (3, 18), (2, 21)):
        for i in range(n):
            _cross5(cv, row, int(11 + (i - (n - 1) / 2) * 4))
    return cv.pattern()


def _grapes():
    cv = Canvas(23, 27)
    for s in (-1, 1):
        cv.leaf(7, 11 + s, -0.55, s, 10, 3.0, 3, 4)
    cv.line(0, 11, 8, 11, 1)
    for n, row in ((5, 9), (4, 12), (3, 15), (4, 18), (3, 21), (2, 24)):
        for i in range(n):
            x = int(11 + (i - (n - 1) / 2) * 4)
            cv.disk(row, x, 1.3, 5)
            cv.put(row, x, 6)
    return cv.pattern()


def _wheat():
    cv = Canvas(15, 29)
    cv.line(4, 7, 28, 7, 3)
    for y in range(4):
        cv.put(y, 7, 2)
    for i in range(6):
        y = 6 + i * 3
        for s in (-1, 1):
            for dy, dx in ((0, 1), (-1, 1), (-1, 2), (-2, 2), (-2, 3), (-3, 3)):
                cv.put(y + dy, 7 + s * dx, 2)
            cv.put(y - 4, 7 + s * 4, 1)
    for s in (-1, 1):
        cv.leaf(27, 7 + s, -1, s * 0.9, 6, 1.2, 3, 4)
    return cv.pattern()


def _wave(n=3):
    """Хвиля з листям і ягодами, крок 16 хрестиків."""
    rise = (6, 6, 5, 4, 3, 2, 2, 2, 2, 2, 3, 4, 5, 6, 6, 6)
    leaf = ((0, 0), (-1, 0), (-1, 1), (-2, 1), (-2, 2), (-1, 2))
    cv = Canvas(16 * n + 1, 13)
    for x in range(16 * n + 1):
        p, down = x % 16, (x // 16) % 2
        cv.put(rise[p] if not down else 12 - rise[p], x, 4)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        mid = 6 + s
        x0 = i * 16 + 7
        _cross5(cv, mid + s, x0)
        cv.put(mid - 2 * s if i % 2 == 0 else mid + 2, x0, 4)
        for dy, dx in leaf:
            cv.put(6 + s * (4 + dy), x0 - 4 - dx, 3)
            cv.put(6 + s * (4 + dy), x0 + 4 + dx, 3)
    return cv.pattern()


def _rose_branch():
    p = M.rose_branch()
    return Pattern(p, p.w, 25)


def _place(items, w, h):
    """items: (візерунок, рядок, стовпець, дзеркально)."""

    def fn(r, c):
        for p, y, x, flip in items:
            a, b = r - y, c - x
            if 0 <= a < p.h and 0 <= b < p.w:
                k = p(a, p.w - 1 - b if flip else b)
                if k is not None:
                    return k
        return None

    return Pattern(fn, w, h)


def _kalyna_birds():
    bird, berry = _rows(BIRD), _kalyna()
    return _place([(berry, 0, 15, False), (bird, 13, 0, False), (bird, 13, 36, True)], 53, 25)


# slug -> (візерунок, група, символ зі сторінки /symbols/, де розмістити)
SPECS = {
    "prostyi-romb": (M.small_rhomb, "geo", "romb", "narrow"),
    "khrestyk-kvitka": (lambda: _rows(KHREST), "geo", "khrest", "narrow"),
    "chotyrypeliustkova-kvitka": (lambda: _rows(FLOWER), "plant", None, "narrow"),
    "mak": (lambda: _rows(POPPY), "plant", None, "column"),
    "soniashnyk": (lambda: _rows(SUNFLOWER), "plant", None, "column"),
    "kryvulka": (
        lambda: _band(stack((5, b_kryv(5, 0)), (1, None), (5, b_kryv(5, 1))), 33, 11),
        "band",
        "kryvulka",
        "narrow",
    ),
    "zubchyky": (
        lambda: _band(stack((4, b_teeth(4, 0)), (4, b_teeth(4, 1, flip=True))), 32, 8),
        "band",
        None,
        "narrow",
    ),
    "lantsiuzhok-z-rombiv": (
        lambda: _band(
            stack((1, b_line(1)), (1, None), (5, b_chain(0, 2)), (1, None), (1, b_line(1))), 35, 9
        ),
        "band",
        "romb",
        "narrow",
    ),
    "baraniachi-rizhky": (lambda: repeat(_rows(RIZHKY), 2, 3), "band", None, "narrow"),
    "romb-i-kvitka": (
        lambda: _alternate(_rows(TINY), _rows(FLOWER), 2, 2),
        "band",
        "romb",
        "narrow",
    ),
    "khvylia-z-lystiam": (_wave, "band", None, "wide"),
    "vosmykutna-zirka": (_star8, "geo", "zirka", "column"),
    "romb-iz-khrestykom": (lambda: M.rich(9, "rhomb"), "geo", "romb", "column"),
    "romb-iz-rizhkamy": (M.hook, "geo", "romb", "wide"),
    "rozeta-z-lystiam": (lambda: M.star(10), "geo", "zirka", "wide"),
    "sontse": (M.sun, "geo", "sontse", "wide"),
    "khrest": (M.cross, "geo", "khrest", "column"),
    "kalyna": (_kalyna, "plant", "kalyna", "wide"),
    "kolosok": (_wheat, "plant", None, "column"),
    "dubovyi-lystok": (M.oak, "plant", "sosonka", "column"),
    "vynohrad": (_grapes, "plant", "vynohrad", "wide"),
    "sosonka": (M.sosonka, "plant", "sosonka", "column"),
    "ruzha": (M.rose, "plant", "ruzha", "wide"),
    "hilka-ruzhi": (_rose_branch, "plant", "ruzha", "wide"),
    "vazon": (M.lily, "plant", "vazon", "towel"),
    "derevo-zhyttia": (M.tree, "plant", "derevo", "towel"),
    "ptashka": (lambda: _rows(BIRD), "bird", "ptakh", "towel"),
    "pivnyk": (lambda: _rows(ROOSTER), "bird", "ptakh", "towel"),
    "kalyna-z-ptashkamy": (_kalyna_birds, "bird", "kalyna", "towel"),
    "ptashky-bilia-kvitky": (M.birds_tree, "bird", "ptakh", "towel"),
}

# символ -> узор для посилання «Взяти узор» зі сторінки символів
SYMBOL_UZOR = {
    "romb": "prostyi-romb",
    "khrest": "khrest",
    "zirka": "vosmykutna-zirka",
    "sontse": "sontse",
    "kryvulka": "kryvulka",
    "derevo": "derevo-zhyttia",
    "vazon": "vazon",
    "ruzha": "ruzha",
    "kalyna": "kalyna",
    "vynohrad": "vynohrad",
    "sosonka": "sosonka",
    "ptakh": "ptashka",
}


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _trim(p):
    """Сітка рядками без порожніх країв."""
    g = [[p(r, c) for c in range(p.w)] for r in range(p.h)]
    g = [r for i, r in enumerate(g) if any(any(k is not None for k in q) for q in g[: i + 1])]
    while g and all(k is None for k in g[-1]):
        g.pop()
    cols = [c for c in range(p.w) if any(r[c] is not None for r in g)]
    return ["".join("." if k is None else str(k) for k in r[cols[0] : cols[-1] + 1]) for r in g]


@cache
def patterns():
    out = {}
    for slug, (make, group, symbol, place) in SPECS.items():
        grid = _trim(make())
        text = "".join(grid)
        stitches = len(text) - text.count(".")
        colors = len(set(text) - {"."})
        level = "easy" if stitches <= 150 else "medium" if stitches <= 350 else "hard"
        out[slug] = {
            "slug": slug,
            "grid": grid,
            "w": len(grid[0]),
            "h": len(grid),
            "stitches": stitches,
            "colors": colors,
            "level": level,
            "group": group,
            "symbol": symbol,
            "place": place,
        }
    return out


@cache
def thread_map():
    """Колір палітри -> найближча нитка DMC."""
    return {c: list(nearest_dmc(c)) for pal in PALETTES.values() for c in pal}


def image_path(slug):
    return f"schemes/uzory/{slug}.webp"


def cm(cells, count=14):
    return round(cells / count * 2.54, 1)


def cards(lang):
    text = data()["en" if lang == "en" else "uk"]
    symbols_url = reverse("patterns:symbols")
    out = []
    for slug, p in patterns().items():
        name = text["names"][slug]
        out.append(
            {
                **p,
                "name": name,
                "alt": text["alt"].format(name=name, w=p["w"], h=p["h"]),
                "image": static(image_path(slug)),
                "srcset": srcset(f"/static/{image_path(slug)}", 320),
                "level_name": text["levels"][p["level"]],
                "place_name": text["places"][p["place"]],
                "cm_w": cm(p["w"]),
                "cm_h": cm(p["h"]),
                "meaning": text["meanings"].get(p["symbol"] or ""),
                "meaning_url": f"{symbols_url}#symbol-{p['symbol']}" if p["symbol"] else None,
            }
        )
    return out
