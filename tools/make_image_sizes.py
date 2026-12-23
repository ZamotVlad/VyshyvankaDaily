"""Робить менші копії обкладинок статей (400 і 800 px) та узорів (320 px) для srcset.

python tools/make_image_sizes.py
Запускати після додавання нової обкладинки або `render_uzory`.
"""

import re
from pathlib import Path

from PIL import Image

STATIC = Path(__file__).resolve().parent.parent / "static"
SIZED = re.compile(r"-(320|400|800)\.webp$")


def covers():
    import json

    data = json.loads((STATIC.parent / "blog_posts.json").read_text(encoding="utf-8"))
    for post in data:
        for lang in ({}, post["uk"], post["en"]):
            url = {**post, **lang}.get("cover_image_url") or ""
            if "/static/" in url:
                yield STATIC / url.split("/static/", 1)[1]


def make(path, width):
    target = path.with_name(f"{path.stem}-{width}.webp")
    with Image.open(path) as img:
        if img.width <= width:
            return
        small = img.convert("RGB").resize(
            (width, round(img.height * width / img.width)), Image.LANCZOS
        )
    # Копія має бути помітно легшою за оригінал
    limit = path.stat().st_size * 0.7
    for quality in range(78, 39, -6):
        small.save(target, "WEBP", quality=quality, method=6)
        if target.stat().st_size <= limit:
            break


if __name__ == "__main__":
    for cover in sorted(set(covers())):
        for width in (400, 800):
            make(cover, width)
    for pattern in sorted((STATIC / "schemes/uzory").glob("*.webp")):
        if not SIZED.search(pattern.name):
            make(pattern, 320)
