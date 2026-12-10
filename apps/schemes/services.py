"""Схеми для вишивки з сорочки генератора: ті самі візерунки, що й в орнаменті дня."""

from datetime import date, timedelta
from functools import lru_cache

from apps.patterns.models import Region
from apps.patterns.services.gen2.grid import BIG
from apps.patterns.services.gen2.regions import build_shirt
from apps.patterns.services.gen2.shirt import Shirt
from apps.patterns.services.rotation import get_region_for_date, region_cycle
from apps.patterns.services.seed import get_rng

PARTS = ("pazukha", "ustavka", "cuff")
MAX_SIDE = 120


class _Recorder(Shirt):
    """Сорочка, що запам'ятовує візерунки до обрізання формою рукава чи коміра."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.seen = {}

    def _keep(self, name, fn, width=0):
        self.seen.setdefault(name, (fn, width))

    def pazukha(self, fn, width, *args, **kwargs):
        self._keep("pazukha", fn, width)
        return super().pazukha(fn, width, *args, **kwargs)

    def pazukha_columns(self, fn, *args, **kwargs):
        self._keep("pazukha", fn, fn.w)
        return super().pazukha_columns(fn, *args, **kwargs)

    def stripes(self, fn, width, *args, **kwargs):
        self._keep("stripe", fn, width)
        return super().stripes(fn, width, *args, **kwargs)

    def ustavka(self, band, *args, **kwargs):
        self._keep("ustavka", band)
        return super().ustavka(band, *args, **kwargs)

    def cuffs(self, band, *args, **kwargs):
        self._keep("cuff", band)
        return super().cuffs(band, *args, **kwargs)


def recorded_shirt(day: date):
    """Та сама сорочка, що й в орнаменті дня: той самий порядок витрат rng."""
    region = get_region_for_date(day)
    motifs = list(region.compatible_motifs.verified().order_by("pk"))
    rng = get_rng(day)
    rng.sample(motifs, k=min(len(motifs), 3))
    colors = list(region.dominant_colors or [])
    return region, build_shirt(region.slug, rng, colors, region_cycle(day), shirt_cls=_Recorder)


def _period(get, length, other):
    """Найменший крок p, з яким візерунок повторюється вздовж осі."""
    for p in range(2, MAX_SIDE // 2 + 1):
        if all(get(i, j) == get(i + p, j) for i in range(p + 1) for j in range(other)):
            return p
    return None


def _pack(grid, palette):
    h, w = len(grid), len(grid[0]) if grid else 0
    cells = [[r, c, k] for r, row in enumerate(grid) for c, k in enumerate(row) if k is not None]
    return {"w": w, "h": h, "cells": cells, "palette": list(palette)}


def _band(fn, palette):
    """Горизонтальна смуга (уставка, манжет): висота відома, по ширині - 2 повтори."""
    h = fn.h or 9

    def get(c, r):
        return fn(r, c + BIG)

    p = _period(get, MAX_SIDE, h) or 40
    w = 2 * p + 1 if 2 * p + 1 <= MAX_SIDE else p

    # зсув, з яким смуга найсиметричніша: мотив по центру, а не розрізаний
    def score(s):
        return sum(
            fn(r, s + c + BIG) == fn(r, s + w - 1 - c + BIG)
            for r in range(h)
            for c in range(w // 2)
        )

    s = max(range(p), key=score)
    return _pack([[fn(r, s + c + BIG) for c in range(w)] for r in range(h)], palette)


def _column(fn, width, palette):
    """Колона пазухи: ширина відома, по висоті - 2 повтори."""

    def get(r, c):
        return fn(r, c)

    p = _period(get, MAX_SIDE, width) or 40
    h = 2 * p + 1 if 2 * p + 1 <= MAX_SIDE else p
    return _pack([[fn(r, c) for c in range(width)] for r in range(h)], palette)


def parts_for_shirt(sh) -> dict:
    out = {}
    pal = sh.pal
    for key in ("pazukha", "stripe"):
        if key in sh.seen and "pazukha" not in out:
            fn, width = sh.seen[key]
            if width:
                out["pazukha"] = _column(fn, width, pal)
    if "ustavka" in sh.seen:
        out["ustavka"] = _band(sh.seen["ustavka"][0], pal)
    if "cuff" in sh.seen:
        out["cuff"] = _band(sh.seen["cuff"][0], pal)
    return {k: v for k, v in out.items() if v["cells"]}


@lru_cache(maxsize=128)
def parts_for_date(day: date):
    region, sh = recorded_shirt(day)
    return region.slug, parts_for_shirt(sh)


def last_date_for_region(region: Region, today: date) -> date:
    """Останній день (не пізніше today), коли регіон був орнаментом дня."""
    for back in range(0, 120):
        day = today - timedelta(days=back)
        if get_region_for_date(day).pk == region.pk:
            return day
    return today
