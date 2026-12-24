"""PNG з cards.cjs -> static/schemes/fony/lystivka-*.jpg і прев'ю webp: python cards.py <тека>"""

import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "static/schemes/fony"
exif = Image.Exif()
exif[0x8298] = "VyshyvankaDaily, vyshyvankadaily.live"
for src in sorted(Path(sys.argv[1]).glob("??-*.png")):
    lang, slug = src.stem.split("-", 1)
    img = Image.open(src).convert("RGB")
    name = OUT / f"lystivka-{slug}-{lang}"
    img.save(f"{name}.jpg", quality=84, optimize=True, progressive=True, exif=exif.tobytes())
    small = img.resize((480, 600), Image.LANCZOS)
    for quality in range(76, 30, -4):
        small.save(f"{name}-480.webp", quality=quality, method=6)
        if Path(f"{name}-480.webp").stat().st_size < 60_000:
            break
