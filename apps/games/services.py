"""Дані для «Розмальовки»: частини сорочок генератора, обрізані до одного повтору."""

from datetime import date, timedelta
from functools import lru_cache

from apps.patterns.models import Region
from apps.schemes.services import parts_for_date

MAX_SIDE = 40
SETS = 12


def _grid(part):
    g = [[None] * part["w"] for _ in range(part["h"])]
    for r, c, k in part["cells"]:
        g[r][c] = k
    return g


def _period(lines):
    for p in range(4, len(lines)):
        if all(lines[i] == lines[i + p] for i in range(len(lines) - p)):
            return p
    return len(lines)


def _crop(part, vertical):
    g = _grid(part)
    if vertical:
        g = g[: _period(g)]
    else:
        cols = [[row[c] for row in g] for c in range(part["w"])]
        k = _period(cols)
        g = [row[:k] for row in g]
    rows = ["".join("." if v is None else str(v) for v in row) for row in g]
    return {"w": len(rows[0]), "h": len(rows), "g": rows, "pal": part["palette"]}


@lru_cache(maxsize=4)
def coloring_sets(day: date):
    """До 12 сорочок за останні 30 днів (коло ротації): частини, що влазять у поле гри."""
    out, seen = [], set()
    for i in range(30):
        slug, parts = parts_for_date(day - timedelta(days=i))
        need = {"pazukha", "ustavka", "cuff"}
        if slug in seen or slug.startswith("test") or not need <= set(parts):
            continue
        item = {
            "slug": slug,
            "p": _crop(parts["pazukha"], True),
            "u": _crop(parts["ustavka"], False),
            "c": _crop(parts["cuff"], False),
        }
        if max(max(item[k]["w"], item[k]["h"]) for k in "puc") > MAX_SIDE:
            continue
        seen.add(slug)
        out.append(item)
        if len(out) >= SETS:
            break
    return out


def coloring_data(day: date):
    slugs = [s["slug"] for s in coloring_sets(day)]
    names = {r.slug: r.name for r in Region.objects.filter(slug__in=slugs)}
    return [{**s, "r": names.get(s["slug"], "")} for s in coloring_sets(day)]
