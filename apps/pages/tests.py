# Тестів наразі немає — форма контактів видалена (Частина 2 DECISIONS.md),
# FAQ/about/terms/privacy без окремих тестових сценаріїв на цьому етапі.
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
