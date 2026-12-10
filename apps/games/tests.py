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
        self.assertIn("Ігри про українську вишивку", title)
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
