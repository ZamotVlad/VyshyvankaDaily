import hashlib
import json
import re
from datetime import date, timedelta
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.test import TestCase

from . import names, sign
from .models import PollCounter
from .views import _og_png

DATA = Path(__file__).parent / "testdata"
SIGN_JS = Path(settings.BASE_DIR) / "static" / "birthday" / "sign.js"


def _hash(g):
    return hashlib.sha256(json.dumps(g, separators=(",", ":")).encode()).hexdigest()[:16]


class SignTests(TestCase):
    def test_every_date_has_its_own_sign(self):
        seen, day = set(), sign.EPOCH
        while day <= sign.LAST:
            seen.add(tuple(map(tuple, sign.grid(sign.parts(day)))))
            day += timedelta(days=1)
        self.assertEqual(len(seen), sign.DAYS_TOTAL)
        self.assertEqual(sign.DAYS_TOTAL, 73414)
        self.assertGreater(sign.TOTAL, sign.DAYS_TOTAL)

    def test_parts_are_a_bijection_over_all_combinations(self):
        combos = {sign.parts(sign.EPOCH + timedelta(days=i)) for i in range(sign.DAYS_TOTAL)}
        self.assertEqual(len(combos), sign.DAYS_TOTAL)

    def test_sign_is_stable(self):
        # golden: зміна алгоритму змінить знаки людей, тож вона має бути свідомою
        self.assertEqual(sign.parts(date(1998, 5, 21)), (9, 5, 0, 4, 8))
        self.assertEqual(sign.number(date(1998, 5, 21)), 35935)
        self.assertEqual(_hash(sign.grid(sign.parts(date(2000, 1, 1)))), "b739f61231220abb")

    def test_python_matches_js(self):
        expected = json.loads((DATA / "js_grids.json").read_text())
        self.assertGreater(len(expected), 400)
        for iso, h in expected.items():
            self.assertEqual(_hash(sign.grid(sign.parts(date.fromisoformat(iso)))), h, iso)

    def test_js_uses_same_constants(self):
        js = SIGN_JS.read_text()
        self.assertIn("48271", js)
        self.assertIn("12345", js)
        self.assertIn(json.dumps(sign.THIRD).replace(" ", ""), js)

    def test_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            sign.parts(date(1899, 12, 31))
        with self.assertRaises(ValueError):
            sign.parts(date(2101, 1, 1))

    def test_svg_is_decorative_without_label(self):
        svg = sign.svg(sign.grid(sign.parts(date(2000, 1, 1))))
        self.assertIn('aria-hidden="true"', svg)


class BirthdayPageTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_index_is_indexable_with_hreflang(self):
        r = self.client.get("/birthday/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('content="index, follow, max-image-preview:large"', html)
        self.assertIn('hreflang="en"', html)
        self.assertNotIn("X-Robots-Tag", r.headers)
        self.assertIn('"@type": "WebApplication"', html)
        self.assertIn('id="bd-i18n"', html)

    def test_date_page_is_noindex_with_canonical_to_index(self):
        r = self.client.get("/birthday/1998-05-21/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('content="noindex, follow"', html)
        self.assertEqual(r.headers["X-Robots-Tag"], "noindex, follow")
        self.assertRegex(html, r'<link rel="canonical" href="http://testserver/birthday/">')
        self.assertNotIn('<link rel="alternate" hreflang', html)
        self.assertIn('og:url" content="http://testserver/birthday/1998-05-21/"', html)
        self.assertIn("/birthday/1998-05-21/og.png", html)
        self.assertIn("21 травня 1998", html)

    def test_invalid_dates_are_404(self):
        for bad in ("1899-12-31", "2101-01-01", "1998-5-21", "1998-02-30", "abc"):
            self.assertEqual(self.client.get(f"/birthday/{bad}/").status_code, 404, bad)

    def test_english_version(self):
        html = self.client.get("/en/birthday/1998-05-21/").content.decode()
        self.assertIn("21 May 1998", html)
        self.assertIn("Stitch my sign", html)

    def test_go_redirects_valid_date_and_falls_back(self):
        r = self.client.get("/birthday/go/", {"d": 21, "m": 5, "y": 1998})
        self.assertRedirects(r, "/birthday/1998-05-21/", fetch_redirect_response=False)
        for q in ({"d": 30, "m": 2, "y": 2000}, {"d": 1, "m": 1, "y": 1800}, {"d": "x"}, {}):
            r = self.client.get("/birthday/go/", q)
            self.assertRedirects(r, "/birthday/", fetch_redirect_response=False)

    def test_og_image(self):
        r = self.client.get("/birthday/1998-05-21/og.png")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "image/png")
        self.assertTrue(r.content.startswith(b"\x89PNG"))
        self.assertNotEqual(_og_png("1998-05-21", "uk"), _og_png("1998-05-22", "uk"))
        self.assertEqual(self.client.get("/birthday/1800-01-01/og.png").status_code, 404)

    def test_shirt_exists_for_every_listed_region(self):
        html = self.client.get("/birthday/").content.decode()
        regions = json.loads(
            re.search(
                r'<script id="bd-regions" type="application/json">(.*?)</script>', html
            ).group(1)
        )
        self.assertGreater(len(regions), 0)
        shirts = Path(settings.BASE_DIR) / "static" / "birthday" / "shirts"
        for slug, _name in regions:
            self.assertTrue((shirts / f"{slug}.webp").exists(), slug)

    def test_in_sitemap_and_llms(self):
        self.assertIn("/birthday/", self.client.get("/sitemap.xml").content.decode())
        self.assertIn("/birthday/", self.client.get("/llms.txt").content.decode())

    def test_entry_points(self):
        home = self.client.get("/").content.decode()
        self.assertIn('action="/birthday/go/"', home)
        self.assertIn('href="/birthday/"', home)


class PollTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_counts_answers_without_personal_data(self):
        self.client.post("/birthday/poll/", {"answer": "yes"})
        self.client.post("/birthday/poll/", {"answer": "yes"})
        self.client.post("/birthday/poll/", {"answer": "no"})
        poll = PollCounter.objects.get(key="accessory")
        self.assertEqual((poll.yes, poll.no), (2, 1))
        self.assertEqual(
            {f.name for f in PollCounter._meta.fields}, {"id", "key", "yes", "no", "updated_at"}
        )

    def test_rejects_bad_answer_and_get(self):
        self.assertEqual(self.client.post("/birthday/poll/", {"answer": "maybe"}).status_code, 400)
        self.assertEqual(self.client.get("/birthday/poll/").status_code, 405)

    def test_rate_limited(self):
        codes = [
            self.client.post("/birthday/poll/", {"answer": "yes"}).status_code for _ in range(12)
        ]
        self.assertEqual(codes[:10], [200] * 10)
        self.assertEqual(codes[-1], 403)


class AdminTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create_superuser("boss", "boss@example.com", "pw")
        self.client.force_login(user)

    def test_poll_on_dashboard_and_in_sidebar(self):
        PollCounter.objects.create(key="accessory", yes=3, no=1)
        html = self.client.get("/vd/").content.decode()
        self.assertIn("75%", html)
        self.assertIn("/vd/birthday/pollcounter/", html)
        self.assertEqual(self.client.get("/vd/birthday/pollcounter/").status_code, 200)

    def test_support_notes_on_games_schemes_and_articles(self):
        for url in ("/games/pysanka/", "/games/nytka/", "/schemes/"):
            self.assertIn("vd-support-note", self.client.get(url).content.decode(), url)


class NameAlphabetTests(TestCase):
    def test_alphabet_covers_ukrainian_letters(self):
        self.assertEqual(len(names.LETTERS), 33)
        self.assertEqual(len(names.MASKS), 33)

    def test_any_two_letters_differ_by_12_crosses(self):
        grids = [sum(names.motif(c), []) for c in names.LETTERS]
        least = min(
            sum(p != q for p, q in zip(a, b, strict=True))
            for i, a in enumerate(grids)
            for b in grids[:i]
        )
        self.assertEqual(least, 12)

    def test_motifs_are_symmetric(self):
        for letter in names.LETTERS:
            g = names.motif(letter)
            self.assertEqual(g, g[::-1])
            self.assertEqual(g, [r[::-1] for r in g])
            self.assertEqual(g, [list(r) for r in zip(*g, strict=True)])

    def test_alphabet_is_stable(self):
        # golden: зміна масок змінить уже збережені орнаменти людей
        self.assertEqual(_hash([names.LETTERS, names.MASKS]), "19a2158f7b720ba4")
        self.assertEqual(_hash(sorted(names.LATIN.items())), "e30a2ebda26b269d")

    def test_latin_letters_have_distinct_motifs(self):
        self.assertEqual(len(names.LATIN), 26)
        self.assertEqual(len(set(names.LATIN.values())), 26)
        self.assertEqual(names.motif("S"), names.motif("С"))


class NamePageTests(TestCase):
    def test_page_in_both_languages(self):
        uk = self.client.get("/name/")
        self.assertContains(uk, "Закодоване <span>ім'я</span> у вишиванці")
        self.assertContains(uk, '"@type": "WebApplication"')
        self.assertContains(uk, "birthday/og-name-uk")
        en = self.client.get("/en/name/")
        self.assertContains(en, "Your <span>name</span> in Ukrainian embroidery")
        self.assertContains(en, "birthday/og-name-en")
        body = en.content.decode().split('id="nm-form"')[1].split("nm-abc-data")[0]
        self.assertIsNone(re.search("[а-яіїєґ]{3,}", body.split("<footer")[0]))

    def test_inputs_are_never_submitted(self):
        # ім'я не має потрапляти на сервер, тож поля без атрибута name
        html = self.client.get("/name/").content.decode()
        form = html.split('id="nm-form"')[1].split("</form>")[0]
        self.assertNotIn(" name=", form)

    def test_linked_from_site(self):
        home = self.client.get("/").content.decode()
        self.assertIn('href="/name/"', home.split("</header>")[0])
        for url in ("/schemes/", "/name/", "/birthday/"):
            self.assertIn(
                f'href="{url}"', home.split("vd-lang-dd vd-make-dd")[1].split("</details>")[0]
            )
        # форма на головній теж не шле ім'я на сервер
        form = home.split("data-name-form")[1].split("</form>")[0]
        self.assertNotIn(" name=", form)
        self.assertContains(self.client.get("/birthday/"), 'href="/name/"')
        self.assertContains(self.client.get("/sitemap.xml"), "/name/")
        self.assertContains(self.client.get("/llms.txt"), "/name/")

    def test_pattern_is_handed_over_to_schemes(self):
        base = Path(settings.BASE_DIR) / "static"
        for path in ("birthday/name.js", "birthday/birthday.js", "schemes/schemes.js"):
            self.assertIn("vd-scheme-import", (base / path).read_text(encoding="utf-8"), path)
        self.assertContains(self.client.get("/schemes/"), 'id="sch-import"')


class ShirtUrlsTests(TestCase):
    def test_every_region_shirt_has_static_url(self):
        from apps.birthday.views import SHIRTS, _shirt_urls

        urls = _shirt_urls()
        self.assertEqual(set(urls), {p.stem for p in SHIRTS.glob("*.webp")})
        self.assertTrue(all(u.startswith("/static/birthday/shirts/") for u in urls.values()))
