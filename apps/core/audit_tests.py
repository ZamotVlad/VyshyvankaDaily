"""Другий пакет аудиту 23.12: пагінація, мапа сайту, srcset, мова частин, розмітка."""

import json
import re

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.utils import timezone, translation

from apps.blog.models import BlogCategory, BlogPost
from apps.core.lang import mark_ukrainian
from apps.core.sitemaps import UPDATED


def _ld(html):
    return [
        json.loads(x)
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)
    ]


class BlogPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cat = BlogCategory.objects.create(name="Гіди", slug="guides")
        for i in range(14):
            BlogPost.objects.create(
                title=f"Стаття {i}",
                slug=f"s-{i}",
                category=cat,
                body="<p>x</p>",
                status=BlogPost.Status.PUBLISHED,
                published_at=timezone.now(),
            )

    def test_missing_pages_are_404(self):
        for page in ("99", "0", "-1", "abc"):
            self.assertEqual(self.client.get(f"/blog/?page={page}").status_code, 404, page)
        for page in ("", "1", "2"):
            self.assertEqual(self.client.get(f"/blog/?page={page}").status_code, 200, page)

    def test_second_page_has_own_title_canonical_and_hreflang(self):
        html = self.client.get("/blog/?page=2").content.decode()
        self.assertIn("сторінка 2</title>", html)
        self.assertIn('rel="canonical" href="http://testserver/blog/?page=2"', html)
        self.assertIn('hreflang="en" href="http://testserver/en/blog/?page=2"', html)
        self.assertIn('hreflang="x-default" href="http://testserver/blog/?page=2"', html)
        self.assertNotIn("сторінка 1", self.client.get("/blog/").content.decode())

    def test_links_are_clean_and_keep_filter(self):
        html = self.client.get("/blog/").content.decode()
        self.assertIn('href="?page=2" aria-label="Наступна сторінка"', html)
        self.assertNotIn("category=&", html)
        html = self.client.get("/blog/?category=guides&page=2").content.decode()
        self.assertIn('href="?page=1&amp;category=guides"', html)
        self.assertIn('rel="canonical" href="http://testserver/blog/"', html)


class SitemapDatesTests(TestCase):
    def test_every_address_has_date_and_x_default(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        urls = re.findall(r"<url>(.*?)</url>", xml, re.S)
        self.assertGreater(len(urls), 100)
        for url in urls:
            loc = re.search("<loc>(.*?)</loc>", url)[1]
            self.assertRegex(url, r"<lastmod>\d{4}-\d\d-\d\d</lastmod>", loc)
            self.assertIn('hreflang="x-default"', url, loc)
            day = re.search("<lastmod>(.*?)<", url)[1]
            self.assertLessEqual(day, timezone.localdate().isoformat(), loc)
        self.assertNotIn("<priority>", xml)
        self.assertNotIn("<changefreq>", xml)


class ImageSizesTests(SimpleTestCase):
    def test_every_cover_and_pattern_has_smaller_copy(self):
        from PIL import Image

        from apps.schemes.uzory import SPECS, image_path

        static = settings.BASE_DIR / "static"
        posts = json.loads((settings.BASE_DIR / "blog_posts.json").read_text(encoding="utf-8"))
        jobs = [(static / image_path(s), (320,)) for s in SPECS]
        for post in posts:
            for data in (post, post["uk"], post["en"]):
                if "/static/" in (data.get("cover_image_url") or ""):
                    jobs.append((static / data["cover_image_url"].split("/static/")[1], (400, 800)))
        for path, sizes in jobs:
            for size in sizes:
                copy = path.with_name(f"{path.stem}-{size}.webp")
                self.assertTrue(copy.exists(), f"{copy}: запусти tools/make_image_sizes.py")
                with Image.open(copy) as img:
                    self.assertEqual(img.width, size)

    def test_srcset_lists_copies_and_original(self):
        from apps.core.templatetags.assets_tags import srcset

        out = srcset("/static/schemes/uzory/mak.webp", 320)
        self.assertRegex(out, r"^/static/.*mak-320.*\.webp 320w, /static/.*mak.*\.webp 600w$")
        self.assertEqual(srcset("/static/schemes/uzory/mak.webp", 999), "")
        self.assertEqual(srcset("https://example.com/a.webp", 320), "")


class LanguageOfPartsTests(TestCase):
    def test_marks_phrases_but_not_tags(self):
        self.assertEqual(
            mark_ukrainian(
                '<p title="Назва">See Музей Івана Гончара, 2021. <a href="/я/">низь</a></p>'
            ),
            '<p title="Назва">See <span lang="uk">Музей Івана Гончара</span>, 2021. '
            '<a href="/я/"><span lang="uk">низь</span></a></p>',
        )
        self.assertEqual(
            mark_ukrainian("<style>/* так */</style>plain"), "<style>/* так */</style>plain"
        )

    def test_only_on_english_pages_and_escaped(self):
        from apps.core.templatetags.assets_tags import mark_uk

        with translation.override("uk"):
            self.assertEqual(mark_uk("Низь <b>"), "Низь &lt;b&gt;")
        with translation.override("en"):
            self.assertEqual(mark_uk("Низь <b>"), '<span lang="uk">Низь</span> &lt;b&gt;')
        en = self.client.get("/en/symbols/").content.decode()
        self.assertIn('<li><span lang="uk">', en)
        self.assertNotIn('<span lang="uk">', self.client.get("/symbols/").content.decode())


class CollectionSchemaTests(TestCase):
    def test_regions_blog_about(self):
        html = self.client.get("/regions/").content.decode()
        types = {d.get("@type"): d for d in _ld(html)}
        items = types["CollectionPage"]["mainEntity"]
        self.assertEqual(items["numberOfItems"], html.count('"@type": "ListItem"') - 2)
        self.assertIn("BreadcrumbList", types)
        self.assertIn("vd-crumbs", html)
        self.assertIn("CollectionPage", str(_ld(self.client.get("/blog/").content.decode())))
        self.assertIn("AboutPage", str(_ld(self.client.get("/about/").content.decode())))

    def test_symbols_image_and_csp(self):
        response = self.client.get("/symbols/")
        self.assertIn("og/symbols", response.content.decode())
        self.assertIn(
            "form-action 'self' https://accounts.google.com;",
            response["Content-Security-Policy"],
        )


class ModifiedDateSchemaTests(TestCase):
    """Дата оновлення в розмітці така сама, як у мапі сайту."""

    def test_tools_have_modified_date(self):
        pages = {
            "/schemes/": "schemes:tool",
            "/schemes/uzory/": "schemes:uzory",
            "/en/schemes/fony/": "schemes:fony",
            "/games/": "games:list",
            "/games/nytka/": "games:nytka",
            "/birthday/": "birthday:index",
            "/name/": "name",
            "/tattoo/": "tattoo",
            "/calendar/": "calendar",
            "/en/films/": "patterns:films",
            "/photos/": "patterns:photos",
            "/strii/poltavskyi/": "patterns:strii",
            "/regions/": "patterns:region_list",
        }
        for path, name in pages.items():
            with self.subTest(path=path):
                html = self.client.get(path).content.decode()
                self.assertIn(f'"dateModified": "{UPDATED[name].isoformat()}"', html)

    def test_blog_list_has_no_static_date(self):
        self.assertNotIn("dateModified", self.client.get("/blog/").content.decode())
