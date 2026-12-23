import json
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase


class GameListTests(TestCase):
    def test_lists_nytka_in_both_languages(self):
        for prefix in ("", "/en"):
            html = self.client.get(f"{prefix}/games/").content.decode()
            self.assertIn(f'href="{prefix}/games/nytka/"', html)
            self.assertIn("games/nytka/preview", html)

    def test_brand_colored_title(self):
        self.assertContains(self.client.get("/games/"), "<span>Ни</span>тка")
        self.assertContains(self.client.get("/en/games/"), "<span>Ny</span>tka")

    def test_header_and_footer_link_to_games_and_support(self):
        html = self.client.get("/").content.decode()
        self.assertGreaterEqual(html.count('href="/games/"'), 3)
        self.assertGreaterEqual(html.count('href="/support/"'), 3)
        self.assertNotIn('href="https://ko-fi.com', html.split("<main", 1)[0])


class GamesOgImageTests(TestCase):
    def test_one_shared_image_per_language(self):
        for path in ("/games/", "/games/nytka/"):
            self.assertContains(self.client.get(path), "games/og-uk")
            self.assertContains(self.client.get("/en" + path), "games/og-en")


class NytkaPageTests(TestCase):
    def test_page_loads_game_with_strings(self):
        html = self.client.get("/games/nytka/").content.decode()
        self.assertIn("data-nytka", html)
        self.assertIn('games/nytka/nytka.js" defer>', html)
        pattern = r'<script id="nytka-i18n" type="application/json">(.*?)</script>'
        data = re.search(pattern, html, re.S)
        strings = json.loads(data.group(1))
        self.assertIn("imgCopied", strings)
        self.assertEqual(strings["cardUrl"], "vyshyvankadaily.live/games/nytka")
        self.assertIn('download="nytka-ornament.png"', html)
        js = (Path(settings.BASE_DIR) / "static/games/nytka/nytka.js").read_text()
        self.assertNotIn("navigator.share", js)

    def test_controls_hint_for_keys_and_touch(self):
        html = self.client.get("/games/nytka/").content.decode()
        self.assertIn("nytka__ctl--keys", html)
        self.assertIn("nytka__ctl--touch", html)
        en = self.client.get("/en/games/nytka/").content.decode()
        self.assertIn("Arrow keys, WASD or swipe", en)

    def test_video_game_structured_data(self):
        for path in ("/games/", "/games/nytka/"):
            html = self.client.get(path).content.decode()
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
            data = [json.loads(b) for b in blocks]
            text = json.dumps(data, ensure_ascii=False)
            self.assertIn('"VideoGame"', text, path)
            self.assertIn('"isAccessibleForFree": true', text, path)

    def test_sound_button_and_labels(self):
        html = self.client.get("/games/nytka/").content.decode()
        self.assertIn('id="nytka-snd"', html)
        self.assertIn(json.dumps({"soundOn": "Увімкнути звук"})[1:-1], html)
        en = self.client.get("/en/games/nytka/").content.decode()
        self.assertIn('"soundOff": "Mute sound"', en)

    def test_english_strings_and_meta(self):
        html = self.client.get("/en/games/nytka/").content.decode()
        self.assertIn(">Download<", html)
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        self.assertIsNone(re.search("[А-Яа-яІіЇїЄєҐґ]", title))
        self.assertIn("games/og-en", html)

    def test_no_inline_scripts_for_csp(self):
        html = self.client.get("/games/nytka/").content.decode()
        for tag in re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>", html):
            self.assertRegex(tag, r'type="application/(ld\+)?json"')

    def test_game_assets_exist_and_are_light(self):
        base = Path(settings.BASE_DIR) / "static" / "games" / "nytka"
        limits = {"nytka.js": 30, "shirt.svg": 40, "preview.webp": 100, "../og-uk.jpg": 100}
        limits["../og-en.jpg"] = 100
        for name, limit in limits.items():
            self.assertLessEqual((base / name).stat().st_size, limit * 1024, name)

    def test_in_sitemap(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        for path in ("/games/", "/games/nytka/", "/en/games/nytka/", "/support/"):
            self.assertIn(path + "</loc>", xml)


class HomeGamePromoTests(TestCase):
    def test_home_links_to_game_in_both_languages(self):
        promo = 'class="vd-game-promo__link" href="/games/nytka/"'
        self.assertContains(self.client.get("/"), promo)
        self.assertContains(self.client.get("/en/"), 'href="/en/games/nytka/"')

    def test_desktop_language_menu_keeps_both_links(self):
        html = self.client.get("/games/").content.decode()
        menu = html.split('class="vd-lang-dd"', 1)[1].split("</details>", 1)[0]
        self.assertIn('hreflang="uk"', menu)
        self.assertIn('href="/en/games/"', menu)


class GamesSeoTests(TestCase):
    def test_list_title_and_text_with_internal_links(self):
        html = self.client.get("/games/").content.decode()
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        self.assertIn("Ігри про вишиванку", title)
        self.assertIn('href="/regions/"', html.split("vd-games-about", 1)[1])
        self.assertIn('href="/en/symbols/"', self.client.get("/en/games/").content.decode())

    def test_llms_txt_mentions_games(self):
        self.assertContains(self.client.get("/llms.txt"), "/games/nytka/")


class GameSplashTests(TestCase):
    def test_every_game_page_has_brand_splash(self):
        html = self.client.get("/games/nytka/").content.decode()
        self.assertIn("data-game-splash", html)
        self.assertIn('games/splash.js" defer>', html)
        splash = html.split("data-game-splash", 1)[1].split("</div>", 1)[0]
        self.assertEqual(splash.count("<rect"), 41)
        en = self.client.get("/en/games/nytka/").content.decode()
        self.assertIn("a game by VyshyvankaDaily", en)

    def test_header_logo_keeps_sign(self):
        header = self.client.get("/").content.decode().split("</header>", 1)[0]
        self.assertEqual(header.count("<rect"), 41)


def _json_block(html, name):
    m = re.search(rf'<script id="{name}" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


class CatalogGamesTests(TestCase):
    """Вісім ігор зі спільним набором: усе, що вимагає правило для кожної гри."""

    def test_every_game_page_has_required_parts(self):
        from apps.games.catalog import GAMES

        for slug, g in GAMES.items():
            for prefix in ("", "/en"):
                resp = self.client.get(f"{prefix}/games/{slug}/")
                self.assertEqual(resp.status_code, 200, slug)
                html = resp.content.decode()
                a, b = g["split"][2:] if prefix else g["split"][:2]
                self.assertIn(f'<h1 class="vd-game-title"><span>{a}</span>{b}</h1>', html)
                self.assertIn("data-game-splash", html)
                self.assertIn("vd-game-by", html)
                self.assertIn("games/og-", html)
                self.assertIn('"@type": "VideoGame"', html)
                self.assertIn('id="g-snd"', html)
                self.assertIn('id="g-copy"', html)
                self.assertIn('id="g-dl"', html)
                self.assertIn(f"games/{slug}/{slug}.js", html)
                for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
                    self.assertRegex(tag, r'type="application/(ld\+)?json"')
                title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
                self.assertLessEqual(len(title), 70, title)

    def test_en_strings_are_translated(self):
        html = self.client.get("/en/games/pysanka/").content.decode()
        data = _json_block(html, "g-i18n")
        self.assertEqual(data["Зняти віск"], "Remove the wax")
        self.assertEqual(data["_resume"], "Continue")

    def test_list_shows_all_games_with_previews(self):
        from apps.games.catalog import GAMES

        html = self.client.get("/games/").content.decode()
        for slug in ["nytka", *GAMES]:
            self.assertIn(f'href="/games/{slug}/"', html)
            preview = Path(settings.BASE_DIR) / f"static/games/{slug}/preview.webp"
            self.assertTrue(preview.exists())

    def test_sitemap_and_llms_list_games(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/games/pysanka/</loc>", xml)
        self.assertContains(self.client.get("/llms.txt"), "/games/pavuk/")

    def test_removed_games_redirect_to_list(self):
        for slug in ("rozmalovka", "verstat", "herdan", "petrykivka"):
            r = self.client.get(f"/games/{slug}/")
            self.assertEqual(r.status_code, 301)
            self.assertEqual(r["Location"], "/games/")
        self.assertEqual(self.client.get("/en/games/herdan/")["Location"], "/en/games/")
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertNotIn("/games/rozmalovka/", xml)

    def test_unknown_game_404(self):
        self.assertEqual(self.client.get("/games/nemaye/").status_code, 404)


class NoDragControlTests(TestCase):
    """Ігри з перетягуванням мають дотик або клавіатуру (WCAG 2.1.1, 2.5.7)."""

    def test_keyboard_controls_are_wired_and_explained(self):
        from pathlib import Path

        from django.conf import settings

        root = Path(settings.BASE_DIR) / "static/games"
        self.assertIn("VD.pen(", (root / "hlechyk/hlechyk.js").read_text())
        self.assertIn("VD.pen(", (root / "pysanka/pysanka.js").read_text())
        pavuk = (root / "pavuk/pavuk.js").read_text()
        self.assertIn('addEventListener("keydown"', pavuk)
        self.assertIn("sel=sel===d.t?null:d.t", pavuk)
        for slug in ("pavuk", "hlechyk", "pysanka"):
            self.assertContains(self.client.get(f"/games/{slug}/"), "З клавіатури")
            self.assertContains(self.client.get(f"/en/games/{slug}/"), "On a keyboard")


class OtherGamesTests(TestCase):
    def test_game_page_links_to_other_games(self):
        html = self.client.get("/games/pysanka/").content.decode()
        main = html.split("<main", 1)[1].split("</main>", 1)[0]
        for slug in ("nytka", "vinochok", "hlechyk", "pavuk"):
            self.assertIn(f'href="/games/{slug}/"', main)


class GameAboutTextTests(TestCase):
    """Під кожною грою - розповідь про справжнє ремесло з посиланнями й джерелом."""

    SLUGS = ("nytka", "vinochok", "pysanka", "hlechyk", "pavuk")

    def test_every_game_has_three_sections_in_both_languages(self):
        for slug in self.SLUGS:
            for prefix, lang in (("", "uk"), ("/en", "en")):
                html = self.client.get(f"{prefix}/games/{slug}/").content.decode()
                body = html[html.index("vd-game-about") :].split("</main", 1)[0]
                words = len(re.sub(r"<[^>]+>", " ", body).split())
                self.assertGreater(words, 270, (slug, lang, words))
                self.assertGreaterEqual(body.count("<h2>"), 5, (slug, lang))

    def test_links_stay_in_language_and_open(self):
        data = json.loads((Path(__file__).parent / "data" / "about.json").read_text())
        for slug, langs in data.items():
            for lang, item in langs.items():
                text = json.dumps(item, ensure_ascii=False)
                self.assertNotRegex(text, "[—–]")
                for url in re.findall(r'href=\\"([^\\]+)', text):
                    self.assertEqual(url.startswith("/en/"), lang == "en", (slug, url))
                    if "/blog/" not in url:
                        self.assertEqual(self.client.get(url).status_code, 200, url)
