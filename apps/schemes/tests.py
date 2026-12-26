import json
import re
from datetime import date, timedelta
from pathlib import Path

from django.conf import settings
from django.test import TestCase

from apps.patterns.models import Region
from apps.patterns.services.gen2.regions import build_shirt
from apps.patterns.services.rotation import get_region_for_date, region_cycle
from apps.patterns.services.seed import get_rng

from .services import parts_for_date, recorded_shirt

DAY = date(2026, 12, 10)


def _json(html, name):
    m = re.search(rf'<script id="{name}" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


class SchemePartsTests(TestCase):
    def test_same_shirt_as_ornament_of_the_day(self):
        region, rec = recorded_shirt(DAY)
        motifs = list(region.compatible_motifs.verified().order_by("pk"))
        rng = get_rng(DAY)
        rng.sample(motifs, k=min(len(motifs), 3))
        real = build_shirt(region.slug, rng, list(region.dominant_colors or []), region_cycle(DAY))
        self.assertEqual(rec.pid, real.pid)
        self.assertEqual(region, get_region_for_date(DAY))

    def test_every_region_gives_bands_inside_bounds(self):
        regions = Region.objects.verified().count()
        seen = set()
        for i in range(regions):
            slug, parts = parts_for_date(DAY + timedelta(days=i))
            seen.add(slug)
            self.assertIn("ustavka", parts, slug)
            for name, p in parts.items():
                self.assertTrue(p["cells"], (slug, name))
                for r, c, k in p["cells"]:
                    self.assertTrue(0 <= r < p["h"] and 0 <= c < p["w"], (slug, name))
                    self.assertLess(k, len(p["palette"]))
        self.assertEqual(len(seen), regions)


class SchemePagesTests(TestCase):
    def test_tool_page_both_languages(self):
        for prefix, part in (("", "Пазуха"), ("/en", "Chest panel")):
            html = self.client.get(f"{prefix}/schemes/").content.decode()
            self.assertIn("data-scheme", html)
            self.assertIn('schemes/schemes.js" defer>', html)
            self.assertIn('"@type": "WebApplication"', html)
            data = _json(html, "sch-data")
            self.assertTrue(data["parts"])
            self.assertEqual(_json(html, "sch-i18n")["parts"]["pazukha"], part)
            self.assertEqual(html.count("<h1"), 1)
            self.assertIn("<h3>", html)

    def test_no_inline_scripts(self):
        html = self.client.get("/schemes/").content.decode()
        for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
            self.assertRegex(tag, r'type="application/(ld\+)?json"')

    def test_region_page_and_data(self):
        region = Region.objects.verified().order_by("pk").first()
        resp = self.client.get(f"/schemes/{region.slug}/")
        self.assertContains(resp, region.name)
        self.assertContains(resp, 'data-preselect="region"')
        data = self.client.get(f"/schemes/{region.slug}/data.json").json()
        self.assertEqual(data["slug"], region.slug)
        self.assertTrue(data["parts"])
        self.assertEqual(self.client.get("/schemes/nema-takoho/").status_code, 404)

    def test_navigation_links(self):
        html = self.client.get("/").content.decode()
        header = html.split("<main", 1)[0]
        self.assertIn('href="/schemes/"', header)
        self.assertGreaterEqual(html.count('href="/contacts/"'), 2)
        region = Region.objects.verified().order_by("pk").first()
        page = self.client.get(f"/regions/{region.slug}/").content.decode()
        self.assertIn(f'href="/schemes/{region.slug}/"', page)

    def test_sitemap_and_llms(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/schemes/</loc>", xml)
        region = Region.objects.verified().order_by("pk").first()
        self.assertIn(f"/schemes/{region.slug}/</loc>", xml)
        self.assertContains(self.client.get("/llms.txt"), "/schemes/")


class DmcTableTests(TestCase):
    def test_table_shape(self):
        rows = json.loads((Path(settings.BASE_DIR) / "static/schemes/dmc.json").read_text())
        self.assertEqual(len(rows), 454)
        self.assertEqual(len({r[0] for r in rows}), 454)
        for _num, name, hex_ in rows:
            self.assertRegex(hex_, r"^#[0-9A-F]{6}$")
            self.assertTrue(name)
        self.assertIn("310", {r[0] for r in rows})


class SchemeSeoTests(TestCase):
    def test_every_region_has_phrase_and_short_snippets(self):
        from .seo import PHRASES, seo_texts

        for region in Region.objects.verified().exclude(slug__startswith="test"):
            self.assertIn(region.slug, PHRASES)
            for lang, limit in (("uk", 140), ("en", 155)):
                t = seo_texts(region, lang)
                self.assertLessEqual(len(t["title"]), 60, t["title"])
                self.assertLessEqual(len(t["description"]), limit, t["description"])

    def test_region_page_has_unique_parts_table(self):
        html = self.client.get("/schemes/chernivetska-oblast/").content.decode()
        self.assertIn("<title>Схема буковинської вишиванки хрестиком", html)
        self.assertIn("sch-parts", html)
        self.assertIn("DMC", html)
        en = self.client.get("/en/schemes/chernivetska-oblast/").content.decode()
        self.assertIn("Bukovina vyshyvanka cross-stitch pattern", en)

    def test_tool_links_regions_with_query_anchors(self):
        html = self.client.get("/schemes/").content.decode()
        self.assertIn(">Схема полтавської вишиванки</a>", html)


class RegionTextTests(TestCase):
    """Кожна сторінка схеми має власний текст, а не спільний шаблон."""

    def test_texts_exist_for_every_region_and_name_real_threads(self):
        import re

        from .seo import _dmc, neighbours, region_texts

        texts = region_texts()
        numbers = {n for n, _name, _rgb in _dmc()}
        slugs = {r.slug for r in Region.objects.verified().exclude(slug__startswith="test")}
        self.assertEqual(set(texts), slugs)
        linked = set()
        for slug in slugs:
            near = neighbours(slug)
            self.assertTrue(set(near) <= slugs - {slug}, slug)
            self.assertGreaterEqual(len(near), 4, slug)
            linked |= set(near)
            for lang in ("uk", "en"):
                t = texts[slug][lang]
                whole = " ".join([t["lede"], t["h"], *t["body"], t["tip"]])
                self.assertGreater(len(whole.split()), 80, slug)
                self.assertNotRegex(whole, "[—–…]", slug)
                for n in re.findall(r"DMC (\d+)", whole):
                    self.assertIn(n, numbers, slug)
        self.assertEqual(linked, slugs)

    def test_pages_differ(self):
        import re
        from itertools import combinations

        from django.utils.html import strip_tags

        def words(slug, lang):
            url = f"{'/en' if lang == 'en' else ''}/schemes/{slug}/"
            html = self.client.get(url).content.decode()
            text = strip_tags(html[html.index("vd-doc sch-about") : html.index('id="sch-data"')])
            w = re.findall(r"\w+", text.lower())
            return {tuple(w[i : i + 4]) for i in range(len(w) - 3)}

        for lang in ("uk", "en"):
            pages = {
                s: words(s, lang)
                for s in ("poltavska-oblast", "kyivska-oblast", "ar-krym", "lvivska-oblast")
            }
            for a, b in combinations(pages, 2):
                shared = len(pages[a] & pages[b]) / len(pages[a])
                self.assertLess(shared, 0.4, (lang, a, b))


class UzoryTests(TestCase):
    """Бібліотека узорів /schemes/uzory/."""

    def test_grids_images_and_texts_are_complete(self):
        from .uzory import PALETTES, SPECS, SYMBOL_UZOR, data, image_path, patterns

        self.assertEqual(len(patterns()), 30)
        self.assertEqual(len({tuple(p["grid"]) for p in patterns().values()}), 30)
        for slug, p in patterns().items():
            self.assertEqual({len(r) for r in p["grid"]}, {p["w"]}, slug)
            self.assertLessEqual(max(int(k) for r in p["grid"] for k in r if k != "."), 6)
            self.assertTrue((settings.BASE_DIR / "static" / image_path(slug)).exists(), slug)
        self.assertTrue(all(len(v) == 7 for v in PALETTES.values()))
        self.assertLessEqual(set(SYMBOL_UZOR.values()), set(SPECS))
        uk, en = data()["uk"], data()["en"]
        extra = set(en) - set(uk)
        self.assertEqual(set(uk) - set(en), set())
        self.assertTrue(all(k.startswith(("pdf_", "colors_")) for k in extra), extra)
        for t in (uk, en):
            self.assertEqual(set(t["names"]), set(SPECS))
            self.assertLessEqual(len(t["title"]), 60)
            self.assertNotRegex(json.dumps(t, ensure_ascii=False), "[—–]")
        self.assertLessEqual(len(uk["description"]), 140)
        self.assertLessEqual(len(en["description"]), 155)

    def test_numbers_in_text_match_patterns(self):
        from .uzory import cm, patterns

        p = patterns()
        easy = [p[s] for s in ("khrestyk-kvitka", "prostyi-romb", "kryvulka")]
        self.assertEqual(min(x["stitches"] for x in easy), 25)
        self.assertEqual(max(x["stitches"] for x in easy), 66)
        self.assertLessEqual({x["colors"] for x in easy}, {2, 3})
        self.assertEqual((cm(21), cm(21, 16)), (3.8, 3.3))

    def test_page_both_languages(self):
        for prefix, key in (("", "Узори для вишиванки"), ("/en", "Ukrainian embroidery patterns")):
            html = self.client.get(f"{prefix}/schemes/uzory/").content.decode()
            self.assertEqual(html.count("<h1"), 1)
            self.assertIn(key, html)
            self.assertEqual(html.count('class="uz-c"'), 30)
            self.assertIn('"@type": "CollectionPage"', html)
            self.assertNotIn("FAQPage", html)
            for path in re.findall(r'class="uz-m" href="([^"#]+)#([^"]+)"', html):
                self.assertIn(f'id="{path[1]}"', self.client.get(path[0]).content.decode())
            for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
                self.assertRegex(tag, r'type="application/(ld\+)?json"')

    def test_english_page_has_pdf_steps_and_dmc_colours(self):
        html = self.client.get("/en/schemes/uzory/").content.decode()
        self.assertIn("cross-stitch pattern as a PDF</h2>", html)
        codes = ("347 Salmon Very Dark", "310 Black", "336 Navy Blue", "B5200 Snow White, Ecru")
        for code in codes:
            self.assertIn(code, html)
        for slug in ("poltavska-oblast", "ternopilska-oblast", "rivnenska-oblast"):
            self.assertIn(f'href="/en/schemes/{slug}/"', html)
        self.assertIn('id="regions"', self.client.get("/en/schemes/").content.decode())
        self.assertNotIn("PDF</h2>", self.client.get("/schemes/uzory/").content.decode())

    def test_linked_from_symbols_schemes_and_sitemap(self):
        self.assertContains(self.client.get("/symbols/"), "/schemes/uzory/#prostyi-romb")
        self.assertContains(self.client.get("/en/schemes/"), "/en/schemes/uzory/")
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/en/schemes/uzory/</loc>", xml)
        self.assertIn("schemes/uzory/ruzha", xml)
        self.assertContains(self.client.get("/llms.txt"), "/schemes/uzory/")


class FonyTests(TestCase):
    """Фони, рамки й PNG /schemes/fony/."""

    def test_files_and_texts_are_complete(self):
        from PIL import Image

        from .fony import FONY, MOTYVY, RAMKY, SIZE, SOROCHKY, data, fon_path, png_paths, thumb_path

        static = settings.BASE_DIR / "static"
        for slug, group, formats in FONY:
            self.assertIn(group, ("kra", "min", "uz", "tel", "prez"))
            for fmt in formats:
                with Image.open(static / fon_path(slug, fmt)) as img:
                    self.assertEqual(f"{img.width}x{img.height}", SIZE[fmt])
                self.assertLess((static / thumb_path(slug, fmt)).stat().st_size, 100_000, slug)
        for path, width in png_paths():
            with Image.open(static / f"{path}.png") as img:
                self.assertLess(img.convert("RGBA").getpixel((0, 0))[3], 8, path)
            self.assertTrue((static / f"{path}-{width}.webp").exists(), path)
        for lang, limit in (("uk", 140), ("en", 155)):
            t = data()[lang]
            self.assertEqual(set(t["fony"]), {f[0] for f in FONY})
            self.assertEqual(set(t["ramky"]), {str(n) for n in RAMKY})
            self.assertEqual((set(t["sorochky"]), set(t["motyvy"])), (set(SOROCHKY), set(MOTYVY)))
            self.assertLessEqual(len(t["title"]), 60)
            self.assertLessEqual(len(t["description"]), limit)
            self.assertNotRegex(json.dumps(t, ensure_ascii=False), "[—–]")
            # числа в тексті = справжня кількість
            for text in (t["description"], t["lede"]):
                self.assertEqual(
                    [int(n) for n in re.findall(r"\b\d+\b", re.sub("А4|A4", "", text))],
                    [len(FONY), len(RAMKY), len(SOROCHKY) + len(MOTYVY)],
                )
        self.assertEqual(set(data()["uk"]), set(data()["en"]))

    def test_page_both_languages(self):
        from .fony import FONY

        for prefix, key in (("", "фони з вишивкою"), ("/en", "Ukrainian embroidery backgrounds")):
            html = self.client.get(f"{prefix}/schemes/fony/").content.decode()
            self.assertEqual(html.count("<h1"), 1)
            self.assertIn(key, html)
            self.assertEqual(html.count('class="fn-c '), len(FONY))
            self.assertIn('"@type": "CollectionPage"', html)
            self.assertIn('"numberOfItems": 95', html)
            self.assertNotIn("FAQPage", html)
            for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
                self.assertRegex(tag, r'type="application/(ld\+)?json"')

    def test_cards(self):
        from PIL import Image

        from .fony import card_path, cards, data

        self.assertEqual(
            list(data()["uk"]["lystivky"]["items"]), list(data()["en"]["lystivky"]["items"])
        )
        for prefix, lang in (("", "uk"), ("/en", "en")):
            items = data()[lang]["lystivky"]["items"]
            self.assertEqual(len(items), 12)
            for slug in items:
                path = settings.BASE_DIR / "static" / card_path(slug, lang)
                with Image.open(f"{path}.jpg") as img:
                    self.assertEqual(img.size, (1080, 1350))
                self.assertLess(Path(f"{path}-480.webp").stat().st_size, 80_000)
            html = self.client.get(f"{prefix}/schemes/fony/").content.decode()
            section = html[html.index('id="lystivky"') : html.index('id="stikery"')]
            self.assertEqual(section.count("download="), 12)
            self.assertEqual(len({c["alt"] for c in cards(lang)}), 12)

    def test_telegram_stickers(self):
        from .fony import STICKERS_URL, data

        for prefix, lang, footer in (
            ("", "uk", "Стікери в Telegram"),
            ("/en", "en", "Telegram stickers"),
        ):
            t = data()[lang]["stikery"]
            for slug, _ in t["alts"]:
                path = settings.BASE_DIR / f"static/schemes/stikery/kit-khrestyk-{slug}.webp"
                self.assertLess(path.stat().st_size, 40_000)
            html = self.client.get(f"{prefix}/schemes/fony/").content.decode()
            self.assertIn(t["h"], html)
            self.assertEqual(html.count("schemes/stikery/"), 6)
            self.assertEqual(html.count(STICKERS_URL), 2)
            home = self.client.get(f"{prefix}/")
            self.assertContains(home, f'<a href="{STICKERS_URL}" rel="noopener">{footer}</a>', 1)

    def test_linked_from_menu_sitemap_and_llms(self):
        self.assertContains(self.client.get("/en/"), 'href="/en/schemes/fony/"', 3)
        self.assertContains(self.client.get("/schemes/uzory/"), "/schemes/fony/")
        self.assertContains(self.client.get("/llms.txt"), "/schemes/fony/")
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/en/schemes/fony/</loc>", xml)
        self.assertIn("fon-z-vyshyvkoiu-leleka-1080x2340", xml)


class EnglishSchemesTests(TestCase):
    def test_no_ukrainian_text_on_english_page(self):
        import re

        from django.utils.html import strip_tags

        texts = {}
        for url in ("/en/schemes/", "/en/schemes/poltavska-oblast/", "/en/schemes/fony/"):
            html = self.client.get(url).content.decode()
            main = html[html.index("<main") : html.index("</main>")]
            text = strip_tags(re.sub(r"<(script|style)\b.*?</\1>", "", main, flags=re.S))
            self.assertEqual(re.findall(r"[А-ЯІЇЄҐа-яіїєґ]{3,}[^<\n]{0,40}", text), [], url)
            texts[url] = text
        self.assertIn("plus 15% for", texts["/en/schemes/"])


class TattooTests(TestCase):
    """Ескізи тату /tattoo/."""

    def test_every_sketch_has_files_and_texts(self):
        from PIL import Image

        from .tattoo import SKETCHES, data, svg_path, thumb_path

        static = settings.BASE_DIR / "static"
        for slug, (groups, width, height, thumb, _cell, place) in SKETCHES.items():
            svg = (static / svg_path(slug)).read_text()
            self.assertIn(f'viewBox="0 0 {width} {height}"', svg, slug)
            self.assertNotIn("<script", svg)
            with Image.open(static / thumb_path(slug)) as img:
                self.assertEqual(img.size, thumb, slug)
            self.assertLess((static / thumb_path(slug)).stat().st_size, 100_000, slug)
            self.assertIn(place, ("forearm", "wrist", "shoulder"))
            self.assertLessEqual(
                set(groups.split()), {key for key, _ in data()["uk"]["filters"]}, slug
            )
        for lang, limit in (("uk", 140), ("en", 155)):
            t = data()[lang]
            self.assertEqual(set(t["sketches"]), set(SKETCHES))
            self.assertLessEqual(len(t["title"]), 60)
            self.assertLessEqual(len(t["description"]), limit)
            text = json.dumps(t, ensure_ascii=False)
            self.assertNotRegex(text, "[—–]")
            self.assertIn(str(len(SKETCHES)), t["description"])

    def test_smallest_size_keeps_cross_at_two_millimetres(self):
        from .tattoo import SKETCHES, min_cm

        for slug, (groups, width, height, _thumb, cell, _place) in SKETCHES.items():
            if not cell:
                continue
            band = "band" in groups
            side = height if band else max(width, height)
            cross = min_cm(width, height, cell, band) * 10 * cell / side
            self.assertGreaterEqual(cross, 1.99, slug)

    def test_page_in_both_languages(self):
        for prefix, word in (("", "Тату вишиванка"), ("/en", "embroidery tattoo")):
            html = self.client.get(f"{prefix}/tattoo/").content.decode()
            self.assertIn(word, html)
            self.assertEqual(html.count("data-try="), 29)
            self.assertIn('"ItemList"', html)
            self.assertEqual(html.count("<h1"), 1)
        self.assertNotRegex(html.split("<main")[1].split("</main")[0], "[А-Яа-яІіЇїЄє]")


class CalendarTests(TestCase):
    """Календар /calendar/."""

    def test_holidays_match_the_year(self):
        from .calendar_page import data, holidays

        year = data()["year"]
        rows = {lang: data()[lang]["days"] for lang in ("uk", "en")}
        for lang, days in rows.items():
            dates = [(m, d) for m, d, *_ in days]
            self.assertEqual(dates, sorted(dates), lang)
            self.assertEqual(len(holidays(lang, "state")), 11, lang)
        en = [row[:3] for row in rows["en"] if row[2] != "west"]
        self.assertEqual([row[:3] for row in rows["uk"]], en)
        a, b, c = year % 19, year % 4, year % 7
        d = (19 * a + 15) % 30
        julian = date(year, 3, 22) + timedelta(days=d + (2 * b + 4 * c + 6 * d + 6) % 7)
        easter = julian + timedelta(days=13)
        moving = {"Великдень": 0, "Вербна неділя": -7, "Трійця, Зелені свята": 49}
        moving |= {"Вознесіння Господнє": 39, "Початок Великого посту": -48}
        byname = {name: date(year, m, d) for m, d, _, name, _ in rows["uk"]}
        for name, shift in moving.items():
            self.assertEqual(byname[name], easter + timedelta(days=shift), name)
        vyshyvanka = byname["День вишиванки"]
        self.assertEqual((vyshyvanka.weekday(), (vyshyvanka.day - 1) // 7), (3, 2))
        holodomor = byname["День пам'яті жертв голодоморів"]
        self.assertEqual((holodomor.weekday(), (holodomor.day - 1) // 7), (5, 3))

    def test_files_and_texts(self):
        from PIL import Image

        from .calendar_page import ROOT, SIZE, data, page_path

        static = settings.BASE_DIR / "static"
        for lang, limit in (("uk", 140), ("en", 155)):
            t = data()[lang]
            for slug in t["files"]["slugs"]:
                with Image.open(static / page_path(lang, slug)) as img:
                    self.assertEqual(img.size, SIZE, slug)
            for slug in [*t["files"]["slugs"], "cover", "year"]:
                for width in (240, 480, 800):
                    self.assertTrue((static / page_path(lang, slug, f"-{width}.webp")).exists())
            for kind in ("full", "one"):
                pdf = (static / ROOT / t["files"][kind]).read_bytes()
                self.assertTrue(pdf.startswith(b"%PDF"))
            for key in ("months", "months_gen", "find", "scenes"):
                self.assertEqual(len(t[key]), 12, key)
            self.assertLessEqual(len(t["title"]), 60)
            self.assertLessEqual(len(t["description"]), limit)
            self.assertNotRegex(json.dumps(t, ensure_ascii=False), "[—–]")

    def test_page_in_both_languages(self):
        for prefix, words in (
            ("", ("Календар 2027", "2 травня", "Державні свята 2027")),
            ("/en", ("Ukrainian calendar 2027", "Ukrainian Easter", "Public holidays")),
        ):
            html = self.client.get(f"{prefix}/calendar/").content.decode()
            for word in words:
                self.assertIn(word, html)
            self.assertEqual(html.count("data-big="), 12)
            self.assertEqual(html.count("<h1"), 1)
            self.assertIn('"application/pdf"', html)
        self.assertNotRegex(html.split("<main")[1].split("</main")[0], "[А-Яа-яІіЇїЄє]")

    def test_links_lead_to_open_pages(self):
        from .calendar_page import data

        for lang in ("uk", "en"):
            for path, _ in data()[lang]["links"].values():
                if "/blog/" not in path:
                    self.assertEqual(self.client.get(path).status_code, 200, path)

    def test_home_shows_calendar(self):
        for prefix in ("", "/en"):
            html = self.client.get(f"{prefix}/").content.decode()
            self.assertIn('class="vd-cal"', html)
            self.assertIn(f'href="{prefix}/calendar/"', html)
