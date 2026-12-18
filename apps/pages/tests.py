from django.test import TestCase

from apps.pages.models import FAQCategory, FAQItem, StaticPage


class StaticPagesTests(TestCase):
    def test_about_page_returns_200(self):
        response = self.client.get("/about/")
        self.assertEqual(response.status_code, 200)

    def test_terms_page_returns_200(self):
        response = self.client.get("/terms-of-use/")
        self.assertEqual(response.status_code, 200)

    def test_privacy_page_returns_200(self):
        response = self.client.get("/privacy-policy/")
        self.assertEqual(response.status_code, 200)

    def test_contacts_page_returns_200(self):
        response = self.client.get("/contacts/")
        self.assertEqual(response.status_code, 200)


class DynamicStaticPageTests(TestCase):
    def test_existing_slug_returns_200(self):
        page = StaticPage.objects.create(
            title_uk="Тестова сторінка", slug="test-page", body="<p>x</p>"
        )
        response = self.client.get(f"/{page.slug}/")
        self.assertEqual(response.status_code, 200)

    def test_missing_slug_returns_404(self):
        response = self.client.get("/no-such-page/")
        self.assertEqual(response.status_code, 404)


class FaqViewTests(TestCase):
    def test_faq_page_returns_200_and_lists_items(self):
        category = FAQCategory.objects.create(name="Загальні", order=1)
        FAQItem.objects.create(category=category, question="Питання?", answer="Відповідь.", order=1)
        response = self.client.get("/faq/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Питання?")


class SupportPageTests(TestCase):
    def test_kofi_link_and_jar_in_both_languages(self):
        for prefix in ("", "/en"):
            html = self.client.get(f"{prefix}/support/").content.decode()
            self.assertIn('href="https://ko-fi.com/vyshyvankadaily"', html)
            self.assertIn("Monobank", html)

    def test_jar_button_appears_when_url_set(self):
        from apps.pages import views

        url = "https://send.monobank.ua/jar/test"
        old, views.MONOBANK_JAR_URL = views.MONOBANK_JAR_URL, url
        try:
            self.assertContains(self.client.get("/support/"), f'href="{url}"')
        finally:
            views.MONOBANK_JAR_URL = old

    def test_jar_link_without_card_number(self):
        html = self.client.get("/support/").content.decode()
        self.assertIn('href="https://send.monobank.ua/jar/3BmXna4HJa"', html)
        self.assertNotIn("4874", html)
        self.assertNotIn("без реклами", html)


class LegalPagesContentTests(TestCase):
    def test_privacy_matches_site(self):
        html = self.client.get("/privacy-policy/").content.decode()
        self.assertNotIn("не призначений для дітей", html)
        self.assertIn("на сервер не завантажується", html)
        self.assertIn("Ko-fi", html)
        self.assertIn("18 грудня 2026", html)
        self.assertIn("лише кількість відповідей", html)
        en = self.client.get("/en/privacy-policy/").content.decode()
        self.assertIn("never uploaded to the server", en)

    def test_terms_cover_patterns_and_games(self):
        html = self.client.get("/terms-of-use/").content.decode()
        self.assertIn("Схеми в PDF і PNG", html)
        self.assertIn("12 грудня 2026", html)

    def test_about_links_to_sections(self):
        html = self.client.get("/about/").content.decode()
        for url in ("/regions/", "/symbols/", "/blog/", "/schemes/", "/games/", "/support/"):
            self.assertIn(f'href="{url}"', html)
        self.assertNotIn("з'являться матеріали", html)
        self.assertIn('href="https://dou.ua/forums/topic/63986/"', html)
        en = self.client.get("/en/about/").content.decode()
        self.assertIn('href="/en/games/"', en)
        self.assertIn("The games", en)


class FaqGamesSchemesTests(TestCase):
    def test_games_and_schemes_faq_in_both_languages(self):
        html = self.client.get("/faq/").content.decode()
        self.assertIn("Ігри й схеми", html)
        self.assertIn("Чи є на сайті ігри?", html)
        self.assertIn("Де взяти безкоштовну схему вишиванки?", html)
        en = self.client.get("/en/faq/").content.decode()
        self.assertIn("Games and cross-stitch patterns", en)
        self.assertIn("Is my photo uploaded to the server", en)
