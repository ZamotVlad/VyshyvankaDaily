"""Календар: сцени хрестиком -> сторінки -> static/calendar/.

python tools/calendar/build.py
Дати й тексти - apps/schemes/data/calendar.json, новий рік міняти там.
Потрібні node + playwright і Pillow.
"""

import calendar
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "static/calendar"
DATA = json.loads((ROOT / "apps/schemes/data/calendar.json").read_text(encoding="utf-8"))
YEAR = DATA["year"]
TMP = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp())
TMP.mkdir(parents=True, exist_ok=True)
FONTS = [
    ("U", "unbounded", "200 900", ""),
    ("U", "unbounded-cyrillic-ext", "200 900", "U+460-52F"),
    ("V", "vdserif-400", "400", ""),
    ("V", "vdserif-700", "700", ""),
    ("V", "ptserif-400-cyrillic-ext", "400", "U+460-52F"),
    ("V", "ptserif-700-cyrillic-ext", "700", "U+460-52F"),
]
CSS = "".join(
    f"@font-face{{font-family:{n};font-weight:{w};src:url(file://{ROOT}/static/fonts/{f}.woff2)"
    + (f";unicode-range:{r}" if r else "")
    + "}"
    for n, f, w, r in FONTS
) + (HERE / "page.css").read_text(encoding="utf-8")
A4 = (1241, 1755)
HEIGHT = {4: 23.4, 5: 18.9, 6: 16}


def footer(text):
    logo = "<span class=lo>Vyshyvanka<i>Daily</i></span>"
    return f"<div class=l>{logo}<span>{text}</span><span>vyshyvankadaily.live</span></div>"


def cover(t):
    band = "<div class=band><img class=im src=a11.jpg></div>"
    return (
        f"<section class=c><img class=im src=a0.jpg>{band}<div class=ct><div class=y>{YEAR}</div>"
        f"<h1>{t['cover_title']}</h1><p>{t['cover_text']}</p></div>{footer('')}</section>"
    )


def month_page(t, m):
    days = {d: (short, kind == "state") for mm, d, kind, _, short in t["days"] if mm == m and short}
    weeks = calendar.Calendar(0).monthdayscalendar(YEAR, m)
    rows = ""
    for week in weeks:
        rows += "<tr>"
        for d in week:
            name, state = days.get(d, ("", False))
            css = "h" if state else "n" if name else ""
            rows += (
                f'<td class="{css}">' + (f"<b>{d}</b><span>{name}</span>" if d else "") + "</td>"
            )
        rows += "</tr>"
    head = "".join(f"<th>{x}</th>" for x in t["week"])
    return (
        f'<section><img class=im src=a{m}.jpg><div class=w style="--h:{HEIGHT[len(weeks)]}mm">'
        f"<h2>{t['months'][m - 1]}<i>{YEAR}</i></h2><table><tr>{head}</tr>{rows}</table></div>"
        f"<p class=z><b>{t['find_label']}</b>{t['find'][m - 1]}.</p>{footer(t['legend'])}</section>"
    )


def year_page(t):
    red = {(m, d) for m, d, kind, _, short in t["days"] if kind == "state"}
    dot = {(m, d) for m, d, kind, _, short in t["days"] if kind != "state" and short}
    grid = ""
    for m in range(1, 13):
        head = "".join(f"<th>{x}</th>" for x in t["week"])
        rows = "".join(
            "<tr>"
            + "".join(
                f'<td class="{"h" if (m, d) in red else "n" if (m, d) in dot else ""}">'
                f"{f'<b>{d}</b>' if d else ''}</td>"
                for d in week
            )
            + "</tr>"
            for week in calendar.Calendar(0).monthdayscalendar(YEAR, m)
        )
        grid += f"<div><h3>{t['months'][m - 1]}</h3><table><tr>{head}</tr>{rows}</table></div>"
    return (
        f"<section class=yr><div class=art><img class=im src=a0.jpg></div><h1>{t['one_title']}</h1>"
        f"<div class=g>{grid}</div>{footer(t['legend'])}</section>"
    )


def webp(image, width, name, quality=80):
    height = round(image.height * width / image.width)
    image.resize((width, height), Image.LANCZOS).save(OUT / name, quality=quality, method=6)


def main():
    OUT.mkdir(exist_ok=True)
    jobs = []
    for lang in ("uk", "en"):
        t = DATA[lang]
        pages = {
            "full": cover(t) + "".join(month_page(t, m) for m in range(1, 13)),
            "one": year_page(t),
        }
        for kind, body in pages.items():
            html = TMP / f"{lang}-{kind}.html"
            html.write_text(
                f"<!doctype html><html lang={lang}><meta charset=utf-8><style>{CSS}</style>{body}",
                encoding="utf-8",
            )
            jobs.append([str(html), str(OUT / t["files"][kind]), str(TMP / f"{lang}-{kind}-")])
    subprocess.run(["node", str(HERE / "render.cjs"), str(TMP), json.dumps(jobs)], check=True)
    for lang in ("uk", "en"):
        files = DATA[lang]["files"]
        for i, slug in enumerate(files["slugs"], 1):
            page = Image.open(TMP / f"{lang}-full-{i}.png").convert("RGB").crop((0, 0, *A4))
            page.save(OUT / f"{files['month']}{slug}.jpg", quality=84, optimize=True)
            webp(page, 240, f"{files['month']}{slug}-240.webp")
            webp(page, 480, f"{files['month']}{slug}-480.webp")
            webp(page, 800, f"{files['month']}{slug}-800.webp")
        for kind, name in (("full", "cover"), ("one", "year")):
            page = Image.open(TMP / f"{lang}-{kind}-0.png").convert("RGB")
            webp(page, 240, f"{files['month']}{name}-240.webp")
            webp(page, 480, f"{files['month']}{name}-480.webp")
            webp(page, 800, f"{files['month']}{name}-800.webp")
    art = Image.open(TMP / "a0.jpg").convert("RGB")
    art.crop((0, 60, 1653, 928)).resize((1200, 630), Image.LANCZOS).save(OUT / "og.jpg", quality=86)


main()
