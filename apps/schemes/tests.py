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
