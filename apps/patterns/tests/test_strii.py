import json
import re

from django.contrib.staticfiles import finders
from django.test import TestCase

from apps.patterns.services import strii


class StriiPageTests(TestCase):
    def test_both_languages_render_all_items_and_schema(self):
        for prefix, lang in (("", "uk"), ("/en", "en")):
            with self.subTest(lang=lang):
                response = self.client.get(f"{prefix}/strii/poltavskyi/")
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                for item in strii.data()["items"]:
                    self.assertIn(f'id="{item["id"]}"', html)
                    self.assertIn(item[lang]["lead"], html)
                for kind in ("Article", "FAQPage", "DefinedTermSet", "BreadcrumbList"):
                    self.assertIn(f'"@type": "{kind}"', html)
                for block in re.findall(
                    r'<script type="application/ld\+json">(.*?)</script>', html
                ):
                    json.loads(block)

    def test_text_fits_search_result(self):
        for lang, limit in (("uk", 155), ("en", 155)):
            text = strii.data()[lang]
            self.assertLessEqual(len(text["title"]), 60)
            self.assertLessEqual(len(text["description"]), limit)
            self.assertNotEqual(text["title"], text["h1"])

    def test_static_files_exist(self):
        paths = [strii.figure_path(w) for w in strii.FIGURE_WIDTHS]
        paths += [strii.detail_path(i["id"]) for i in strii.data()["items"]]
        for path in [*paths, "strii/og.jpg", "strii/strii.css", "strii/strii.js"]:
            with self.subTest(path=path):
                self.assertIsNotNone(finders.find(path))

    def test_no_dashes_and_no_non_commercial_photos(self):
        raw = strii.DATA_FILE.read_text(encoding="utf-8")
        self.assertNotIn("—", raw)
        self.assertNotIn("–", raw)
        for item in strii.items("uk"):
            if item["photo"]:
                self.assertNotIn("NC", item["photo"]["license"])

    def test_linked_from_menu_and_region(self):
        for path in ("/regions/", "/regions/poltavska-oblast/"):
            with self.subTest(path=path):
                html = self.client.get(path).content.decode()
                self.assertIn('href="/strii/poltavskyi/"', html)
