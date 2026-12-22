"""Картинки узорів для static/schemes/uzory/ (запускати після зміни узорів)."""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from apps.schemes.uzory import PALETTES, image_path, patterns

LINEN = "#F4EFE6"
SS = 3


def _shade(color, f=0.72):
    return tuple(int(int(color[i : i + 2], 16) * f) for i in (1, 3, 5))


def draw(d, grid, x0, y0, s, palette):
    a, b, w = s * 0.17, s * 0.83, max(1, round(s * 0.31))
    rad = w / 2
    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            if k == ".":
                continue
            x, y, col = x0 + c * s, y0 + r * s, palette[int(k)]
            for p, q, fill in (
                ((x + b, y + a), (x + a, y + b), _shade(col)),
                ((x + a, y + a), (x + b, y + b), col),
            ):
                d.line([p, q], fill=fill, width=w)
                for cx, cy in (p, q):
                    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=fill)


def picture(grid, size=600, pad=0.1):
    big = size * SS
    im = Image.new("RGB", (big, big), LINEN)
    h, w = len(grid), len(grid[0])
    # вузька смуга показана великою і виходить за краї
    s = big / 24 if w / h > 3 else min(big * (1 - 2 * pad) / max(w, h), big / 16)
    draw(ImageDraw.Draw(im), grid, (big - w * s) / 2, (big - h * s) / 2, s, PALETTES["red"])
    return im.resize((size, size), Image.LANCZOS)


def og():
    w, h = 1200 * SS, 630 * SS
    im = Image.new("RGB", (w, h), LINEN)
    d = ImageDraw.Draw(im)
    s = 10 * SS
    names = ("ruzha", "vosmykutna-zirka", "kalyna", "romb-iz-rizhkamy")
    x = 0
    grids = [patterns()[n]["grid"] for n in names]
    gap = (w / s - sum(len(g[0]) for g in grids)) / (len(grids) + 1)
    for g in grids:
        x += gap
        draw(d, g, x * s, (h - len(g) * s) / 2, s, PALETTES["red"])
        x += len(g[0])
    band = patterns()["lantsiuzhok-z-rombiv"]["grid"]
    row = [(r[:-1] * 5)[:120] for r in band]
    draw(d, row, 0, 5 * s, s, PALETTES["red"])
    draw(d, row, 0, h - 14 * s, s, PALETTES["red"])
    return im.resize((1200, 630), Image.LANCZOS)


class Command(BaseCommand):
    help = "Малює картинки узорів у static/schemes/uzory/"

    def handle(self, *args, **options):
        root = Path(settings.BASE_DIR) / "static"
        for slug, p in patterns().items():
            path = root / image_path(slug)
            path.parent.mkdir(parents=True, exist_ok=True)
            picture(p["grid"]).save(path, quality=52, method=6)
        og().save(root / "schemes/uzory/og.jpg", quality=86)
        self.stdout.write(f"Готово: {len(patterns())}")
