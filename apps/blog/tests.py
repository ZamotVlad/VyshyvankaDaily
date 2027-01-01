import re

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.blog.models import BlogCategory, BlogPost, GuestPostSubmission
from apps.patterns.models import Region


class GuestPostSubmissionTests(TestCase):
    def _valid_data(self, honeypot=""):
        return {
            "contact_name": "Тест Тестенко",
            "email": "test@example.com",
            "brand_name": "",
            "proposed_topic": "Тестова тема",
            "proposal_description": "Опис пропозиції.",
            "honeypot": honeypot,
        }

    def test_valid_submission_creates_record(self):
        self.client.post("/blog/propose/", self._valid_data())
        self.assertEqual(GuestPostSubmission.objects.count(), 1)

    def test_honeypot_filled_silently_rejects(self):
        response = self.client.post("/blog/propose/", self._valid_data(honeypot="я бот"))
        self.assertEqual(GuestPostSubmission.objects.count(), 0)
        self.assertEqual(response.status_code, 302)  # той самий "успіх", що й для людини

    def test_rate_limit_blocks_after_threshold(self):
        for _ in range(3):
            self.client.post("/blog/propose/", self._valid_data())
        response = self.client.post("/blog/propose/", self._valid_data())
        self.assertEqual(response.status_code, 403)

    def setUp(self):
        cache.clear()

    def test_page_views_do_not_count_towards_limit(self):
        for _ in range(5):
            self.client.get("/blog/propose/")
        response = self.client.post("/blog/propose/", self._valid_data())
        self.assertEqual(response.status_code, 302)

    def test_limit_is_per_client_ip_behind_proxy(self):
        for i in range(3):
            data = {**self._valid_data(), "email": f"a{i}@example.com"}
            self.client.post("/blog/propose/", data, HTTP_X_FORWARDED_FOR="1.1.1.1")
        data = {**self._valid_data(), "email": "b@example.com"}
        response = self.client.post("/blog/propose/", data, HTTP_X_FORWARDED_FOR="2.2.2.2")
        self.assertEqual(response.status_code, 302)

    def test_submitter_ip_is_last_forwarded_address(self):
        self.client.post(
            "/blog/propose/", self._valid_data(), HTTP_X_FORWARDED_FOR="6.6.6.6, 3.3.3.3"
        )
        self.assertEqual(GuestPostSubmission.objects.get().submitter_ip, "3.3.3.3")


@override_settings(
    CACHES={
        "default": {
            "BACKEND": "django.core.cache.backends.db.DatabaseCache",
            "LOCATION": "django_cache",
        }
    }
)
class GuestPostDatabaseCacheTests(GuestPostSubmissionTests):
    def setUp(self):
        call_command("createcachetable", verbosity=0)
        super().setUp()


class BlogPostSanitizationTests(TestCase):
    def test_disallowed_tags_stripped_on_save(self):
        post = BlogPost.objects.create(
            title="Тест",
            excerpt="Опис",
            body="<p>Текст</p><script>alert(1)</script>",
            category=BlogCategory.objects.create(name="Категорія"),
        )
        self.assertNotIn("<script>", post.body)
        self.assertIn("<p>Текст</p>", post.body)


class BlogSearchTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(
            name_uk="Дослідження", slug="research", is_active=True
        )
        self.post = BlogPost.objects.create(
            title_uk="Символіка Полтавщини",
            slug="poltava-symbolism",
            excerpt_uk="Про техніку білим по білому",
            body="<p>Текст</p>",
            category=self.category,
            status="published",
            published_at=timezone.now(),
        )
        BlogPost.objects.create(
            title_uk="Чернетка про Волинь",
            slug="volyn-draft",
            excerpt_uk="Ще не готово",
            body="<p>Текст</p>",
            category=self.category,
            status="draft",
        )

    def test_search_finds_by_title(self):
        response = self.client.get("/blog/?q=Полтавщини")
        self.assertContains(response, "Символіка Полтавщини")

    def test_search_finds_by_excerpt(self):
        response = self.client.get("/blog/?q=білим")
        self.assertContains(response, "Символіка Полтавщини")

    def test_search_never_returns_drafts(self):
        response = self.client.get("/blog/?q=Волинь")
        self.assertNotContains(response, "Чернетка про Волинь")

    def test_empty_search_returns_all_published(self):
        response = self.client.get("/blog/?q=")
        self.assertContains(response, "Символіка Полтавщини")

    def test_search_preserves_category_filter(self):
        response = self.client.get(f"/blog/?q=Полтавщини&category={self.category.slug}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Символіка Полтавщини")


class RegionLinkingTests(TestCase):
    def setUp(self):
        self.region = Region.objects.create(
            name_uk="Тестовий регіон",
            slug="test-region",
            verification_status="verified",
            is_active=True,
            rotation_order=99,
            dominant_colors=["#000000"],
        )
        self.category = BlogCategory.objects.create(name_uk="Категорія", slug="cat", is_active=True)

    def test_published_post_appears_on_region_page(self):
        BlogPost.objects.create(
            title_uk="Опублікована стаття",
            slug="published-one",
            body="<p>x</p>",
            category=self.category,
            status="published",
            published_at=timezone.now(),
            related_region=self.region,
        )
        response = self.client.get(f"/regions/{self.region.slug}/")
        self.assertContains(response, "Опублікована стаття")

    def test_draft_post_never_appears_on_region_page(self):
        """Найважливіший тест блоку: чернетка не повинна витікати
        на публічну сторінку регіону через зворотний зв'язок."""
        BlogPost.objects.create(
            title_uk="Секретна чернетка",
            slug="secret-draft",
            body="<p>x</p>",
            category=self.category,
            status="draft",
            related_region=self.region,
        )
        response = self.client.get(f"/regions/{self.region.slug}/")
        self.assertNotContains(response, "Секретна чернетка")
        self.assertNotContains(response, "Статті про цей регіон")

    def test_region_page_works_without_any_posts(self):
        response = self.client.get(f"/regions/{self.region.slug}/")
        self.assertEqual(response.status_code, 200)


class BlogDetailDraftAccessTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name="Категорія")
        self.post = BlogPost.objects.create(
            title_uk="Чернетка",
            slug="draft-post",
            body="<p>x</p>",
            category=self.category,
            status="draft",
        )

    def test_anonymous_gets_404_on_draft(self):
        response = self.client.get(f"/blog/{self.post.slug}/")
        self.assertEqual(response.status_code, 404)

    def test_staff_can_view_draft(self):
        staff = get_user_model().objects.create_user(
            username="editor", password="pass12345", is_staff=True
        )
        self.client.force_login(staff)
        response = self.client.get(f"/blog/{self.post.slug}/")
        self.assertEqual(response.status_code, 200)


class BlogCategoryFilterTests(TestCase):
    def test_filter_by_category(self):
        cat_a = BlogCategory.objects.create(name="А", slug="a")
        cat_b = BlogCategory.objects.create(name="Б", slug="b")
        BlogPost.objects.create(
            title_uk="Пост А",
            slug="post-a",
            body="<p>x</p>",
            category=cat_a,
            status="published",
            published_at=timezone.now(),
        )
        BlogPost.objects.create(
            title_uk="Пост Б",
            slug="post-b",
            body="<p>x</p>",
            category=cat_b,
            status="published",
            published_at=timezone.now(),
        )
        response = self.client.get(f"/blog/?category={cat_a.slug}")
        titles = [p.title for p in response.context["page_obj"].object_list]
        self.assertIn("Пост А", titles)
        self.assertNotIn("Пост Б", titles)


class GuestPostProposeViewTests(TestCase):
    def test_get_returns_200(self):
        response = self.client.get("/blog/propose/")
        self.assertEqual(response.status_code, 200)

    def test_honeypot_filled_shows_success_without_saving(self):
        from apps.blog.models import GuestPostSubmission

        response = self.client.post(
            "/blog/propose/",
            {
                "author_name": "Бот",
                "author_email": "bot@example.com",
                "topic": "Тема",
                "honeypot": "заповнено",
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(GuestPostSubmission.objects.exists())


class GuestPostFormLabelTests(TestCase):
    def test_labels_follow_page_language(self):
        uk = self.client.get("/blog/propose/").content.decode()
        en = self.client.get("/en/blog/propose/").content.decode()
        self.assertIn("Ваше ім&#x27;я", uk)
        self.assertNotIn("Contact name", uk)
        self.assertIn("Your name", en)
        self.assertIn("About your proposal", en)
        self.assertIn("Type of collaboration", en)


class GuestPostAdminTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser("admin", "a@example.com", "pass")
        self.client.force_login(user)
        self.submission = GuestPostSubmission.objects.create(
            contact_name="Spam Bot",
            email="bot@example.com",
            proposed_topic="Pdf Gratis",
            proposal_description='<script>alert(1)</script><a href="https://spam.example">x</a>',
        )

    def test_changelist_shows_columns(self):
        response = self.client.get(reverse("admin:blog_guestpostsubmission_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pdf Gratis")
        self.assertContains(response, "bot@example.com")

    def test_change_page_escapes_submission_text(self):
        response = self.client.get(
            reverse("admin:blog_guestpostsubmission_change", args=[self.submission.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertNotContains(response, 'href="https://spam.example"')

    def test_only_status_is_editable(self):
        url = reverse("admin:blog_guestpostsubmission_change", args=[self.submission.pk])
        self.client.post(url, {"review_status": "rejected", "contact_name": "Змінено"})
        self.submission.refresh_from_db()
        self.assertEqual(self.submission.review_status, "rejected")
        self.assertEqual(self.submission.contact_name, "Spam Bot")

    def test_add_is_disabled(self):
        response = self.client.get(reverse("admin:blog_guestpostsubmission_add"))
        self.assertEqual(response.status_code, 403)


class BlogFeedTests(TestCase):
    def test_feed_returns_200_and_lists_published_post(self):
        category = BlogCategory.objects.create(name="Категорія")
        BlogPost.objects.create(
            title_uk="Стаття у стрічці",
            slug="feed-post",
            excerpt_uk="Опис",
            body="<p>x</p>",
            category=category,
            status="published",
            published_at=timezone.now(),
        )
        response = self.client.get("/blog/feed/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Стаття у стрічці")


class BlogAdminTests(TestCase):
    def test_status_badge_shows_published_color(self):
        from django.contrib import admin as django_admin

        from apps.blog.admin import BlogPostAdmin

        category = BlogCategory.objects.create(name="Категорія")
        post = BlogPost.objects.create(
            title_uk="Тест",
            slug="admin-test",
            body="<p>x</p>",
            category=category,
            status="published",
        )
        admin_instance = BlogPostAdmin(BlogPost, django_admin.site)
        badge = admin_instance.status_badge(post)
        self.assertIn("#3A7D2C", badge)

    def test_keyword_badge_shows_dash_when_empty(self):
        from django.contrib import admin as django_admin

        from apps.blog.admin import BlogPostAdmin

        category = BlogCategory.objects.create(name="Категорія")
        post = BlogPost.objects.create(
            title_uk="Тест 2",
            slug="admin-test-2",
            body="<p>x</p>",
            category=category,
        )
        admin_instance = BlogPostAdmin(BlogPost, django_admin.site)
        badge = admin_instance.keyword_badge(post)
        self.assertIn(">-<", badge)

    def test_category_post_count(self):
        from django.contrib import admin as django_admin

        from apps.blog.admin import BlogCategoryAdmin

        category = BlogCategory.objects.create(name="Категорія")
        BlogPost.objects.create(
            title_uk="Тест 3",
            slug="admin-test-3",
            body="<p>x</p>",
            category=category,
        )
        admin_instance = BlogCategoryAdmin(BlogCategory, django_admin.site)
        annotated = admin_instance.get_queryset(None).get(pk=category.pk)
        self.assertEqual(admin_instance.post_count(annotated), 1)


class BlogCoverAltTests(TestCase):
    def test_cover_alt_is_own_field_not_title(self):
        category = BlogCategory.objects.create(name_uk="Техніки", slug="tech", is_active=True)
        post = BlogPost.objects.create(
            category=category,
            title_uk="Символіка Полтавщини",
            slug="cover-alt",
            excerpt_uk="Опис",
            body="<p>Текст</p>",
            cover_image_url="https://example.com/sorochka.webp",
            cover_image_alt_uk="Сорочка з Полтавщини, біла гладь",
            status="published",
            published_at=timezone.now(),
        )
        for url in ("/blog/", f"/blog/{post.slug}/"):
            html = self.client.get(url).content.decode()
            self.assertIn('alt="Сорочка з Полтавщини, біла гладь"', html)
            self.assertNotIn('alt="Символіка Полтавщини"', html)


class BlogEnglishBodyTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name_uk="Стиль", slug="style", is_active=True)

    def _post(self, slug, body_en=""):
        return BlogPost.objects.create(
            category=self.category,
            title_uk="Стаття",
            title_en="Article",
            slug=slug,
            excerpt_uk="Опис",
            body="<p>Український текст</p>",
            body_en=body_en,
            status="published",
            published_at=timezone.now(),
        )

    def test_en_page_shows_english_body_and_is_indexable(self):
        post = self._post("with-en", "<p>English text</p>")
        html = self.client.get(f"/en/blog/{post.slug}/").content.decode()
        self.assertIn("English text", html)
        self.assertNotIn("Український текст", html)
        self.assertIn('content="index, follow, max-image-preview:large"', html)

    def test_en_page_without_english_is_noindex(self):
        post = self._post("no-en")
        html = self.client.get(f"/en/blog/{post.slug}/").content.decode()
        self.assertIn('content="noindex, follow"', html)
        uk_html = self.client.get(f"/blog/{post.slug}/").content.decode()
        self.assertIn('content="index, follow, max-image-preview:large"', uk_html)

    def test_sitemap_lists_en_only_with_english(self):
        self._post("with-en", "<p>English</p>")
        self._post("no-en")
        body = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/en/blog/with-en/", body)
        self.assertNotIn("/en/blog/no-en/", body)
        self.assertIn("/blog/no-en/", body)

    def test_figures_survive_sanitizing(self):
        post = self._post(
            "figs",
            '<figure class="vd-figure--pair"><img src="/static/a.webp" alt="Опис" '
            'width="10" height="10" loading="lazy" onerror="x()"><figcaption>Фото</figcaption>'
            '</figure><aside class="vd-callout"><p>Факт</p></aside>',
        )
        post.refresh_from_db()
        self.assertIn('<figure class="vd-figure--pair">', post.body_en)
        self.assertIn('alt="Опис"', post.body_en)
        self.assertIn("<figcaption>Фото</figcaption>", post.body_en)
        self.assertIn('<aside class="vd-callout">', post.body_en)
        self.assertNotIn("onerror", post.body_en)


class LoadBlogPostsCommandTests(TestCase):
    def setUp(self):
        from apps.blog.models import Author

        Author.objects.create(name_uk="Владислав Замотайло", name_en="Vladyslav Zamotailo")

    def test_article_file_loads_and_is_idempotent(self):
        import io
        import json
        from pathlib import Path

        call_command("load_blog_posts", "blog_posts.json", stdout=io.StringIO())
        call_command("load_blog_posts", "blog_posts.json", stdout=io.StringIO())
        post = BlogPost.objects.get(slug="z-chym-nosyty-vyshyvanku")
        entries = json.loads(Path("blog_posts.json").read_text(encoding="utf-8"))
        self.assertEqual(BlogPost.objects.count(), len(entries))
        self.assertEqual(post.status, "published")
        self.assertIsNotNone(post.published_at)
        self.assertEqual(post.blog_author.name_uk, "Владислав Замотайло")
        self.assertTrue(post.has_english)
        for body in (post.body, post.body_en):
            self.assertNotIn("—", body)
            self.assertNotIn("instagram.com/liliia.rebrik</a>", body)
            self.assertIn("<figure>", body)
        self.assertIn('href="/regions/poltavska-oblast/"', post.body)
        self.assertIn('href="/en/regions/poltavska-oblast/"', post.body_en)

    def test_reload_without_changes_keeps_updated_at(self):
        import io

        call_command("load_blog_posts", "blog_posts.json", stdout=io.StringIO())
        stamps = dict(BlogPost.objects.values_list("slug", "updated_at"))
        out = io.StringIO()
        call_command("load_blog_posts", "blog_posts.json", stdout=out)
        self.assertEqual(dict(BlogPost.objects.values_list("slug", "updated_at")), stamps)
        self.assertNotIn("оновлено", out.getvalue())
        self.assertIn("без змін", out.getvalue())

    def test_article_images_exist(self):
        import json
        import re
        from pathlib import Path

        from django.conf import settings

        for entry in json.loads(Path("blog_posts.json").read_text(encoding="utf-8")):
            body = entry["uk"]["body"] + entry["en"]["body"]
            self.assertNotRegex(body, r'<img[^>]+src="https?://', entry["slug"])
            paths = set(re.findall(r'src="/static/([^"]+)"', body))
            paths.add(entry["cover_image_url"].split("/static/", 1)[1])
            for path in paths:
                self.assertTrue((Path(settings.BASE_DIR) / "static" / path).exists(), path)

    def test_dry_run_saves_nothing(self):
        import io

        call_command("load_blog_posts", "blog_posts.json", "--dry-run", stdout=io.StringIO())
        self.assertFalse(BlogPost.objects.exists())
        self.assertFalse(BlogCategory.objects.filter(slug="styling").exists())


class FirstArticleSeoTests(TestCase):
    def setUp(self):
        import io

        from apps.blog.models import Author

        Author.objects.create(name_uk="Владислав Замотайло", name_en="Vladyslav Zamotailo")
        call_command("load_blog_posts", "blog_posts.json", stdout=io.StringIO())
        self.post = BlogPost.objects.get(slug="z-chym-nosyty-vyshyvanku")

    def test_seo_title_differs_from_h1_in_both_languages(self):
        for lang in ("uk", "en"):
            title = getattr(self.post, f"title_{lang}")
            seo_title = getattr(self.post, f"seo_title_{lang}")
            keyword = getattr(self.post, f"target_keyword_{lang}")
            self.assertTrue(seo_title)
            self.assertNotEqual(seo_title, title)
            self.assertIn(keyword.lower(), seo_title.lower())

    def test_cover_sits_in_fixed_ratio_frame(self):
        html = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        srcset = r'(?: srcset="[^"]+" sizes="[^"]+")?'
        frame = rf'<div class="vd-article-cover">\s*<img src="[^"]+"{srcset} alt="[^"]*"'
        self.assertRegex(html, frame + r' width="1600" height="900"')

    def test_updated_date_only_after_real_edit(self):
        from datetime import timedelta

        html = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        self.assertNotIn("Оновлено", html)
        BlogPost.objects.filter(pk=self.post.pk).update(
            published_at=self.post.updated_at - timedelta(days=3)
        )
        html = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        self.assertIn("Оновлено", html)
        en = self.client.get(f"/en/blog/{self.post.slug}/").content.decode()
        self.assertIn("Updated", en)

    def test_author_page_has_person_schema_linked_from_article(self):
        import json
        import re

        author = self.post.blog_author
        author.bio_uk = "Засновник проєкту"
        author.save()
        page = self.client.get(f"/blog/author/{author.slug}/").content.decode()
        blocks = [json.loads(b) for b in re.findall(r'application/ld\+json">(.*?)</script>', page)]
        profile = next(b for b in blocks if b.get("@type") == "ProfilePage")
        self.assertEqual(profile["mainEntity"]["description"], "Засновник проєкту")
        article = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        self.assertIn(f'"@id": "{profile["mainEntity"]["@id"]}"', article)
        self.assertNotIn("vd-author-box", article)

    def test_article_sources_section_becomes_citation(self):
        import json

        BlogPost.objects.filter(pk=self.post.pk).update(
            body="<p>Текст.</p><h2>Джерела</h2><ul><li>Кара-Васильєва Т. <i>Історія</i>.</li>"
            "<li>Фото: Commons.</li></ul>"
        )
        page = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        blocks = [json.loads(b) for b in re.findall(r'ld\+json">(.*?)</script>', page, re.S)]
        article = next(b for b in blocks if b.get("@type") == "BlogPosting")
        self.assertEqual(
            article["citation"], [{"@type": "CreativeWork", "name": "Кара-Васильєва Т. Історія."}]
        )

    def test_author_page_description_and_og_image_without_bio(self):
        author = self.post.blog_author
        author.bio = author.bio_uk = author.bio_en = ""
        author.save()
        page = self.client.get(f"/blog/author/{author.slug}/").content.decode()
        desc = re.search(r'<meta name="description" content="([^"]*)"', page).group(1)
        self.assertGreater(len(desc), 100)
        self.assertIn('property="og:image"', page)
        en = self.client.get(f"/en/blog/author/{author.slug}/").content.decode()
        self.assertIn("writes the region descriptions", en)

    def test_author_meta_is_article_author(self):
        html = self.client.get(f"/blog/{self.post.slug}/").content.decode()
        self.assertIn('<meta name="author" content="Владислав Замотайло">', html)
        html = self.client.get(f"/en/blog/{self.post.slug}/").content.decode()
        self.assertIn('<meta name="author" content="Vladyslav Zamotailo">', html)

    def test_only_museum_and_commons_links_are_external(self):
        import re

        for body in (self.post.body, self.post.body_en):
            external = re.findall(r'<a href="(https?://[^"]+)"([^>]*)>', body)
            hosts = {re.sub(r"https?://([^/]+)/.*", r"\1", href) for href, _ in external}
            self.assertEqual(hosts, {"museum.mincult.gov.ua", "commons.wikimedia.org"})
            # Ukrainian Fashion Week - лише текстом (сторінка показу не відповідає)
            self.assertIn("Ukrainian Fashion Week", body)
            for _, attrs in external:
                self.assertIn('rel="noopener"', attrs)
            self.assertNotIn('href="https://www.instagram.com', body)
            self.assertNotIn('href="http://instagram.com', body)


class HomeLatestPostsTests(TestCase):
    def setUp(self):
        self.category = BlogCategory.objects.create(name_uk="Гіди", name_en="Guides", slug="guides")

    def _post(self, slug, days_ago, status=BlogPost.Status.PUBLISHED, **extra):
        return BlogPost.objects.create(
            title_uk=f"Стаття {slug}",
            title_en=f"Article {slug}",
            slug=slug,
            excerpt_uk="Короткий опис.",
            body="<p>" + "слово " * 450 + "</p>",
            category=self.category,
            status=status,
            published_at=timezone.now() - timezone.timedelta(days=days_ago),
            **extra,
        )

    def _block(self, path="/"):
        html = self.client.get(path).content.decode()
        if 'class="vd-latest"' not in html:
            return ""
        return html.split('class="vd-latest"')[1].split("</section>")[0]

    def test_no_block_without_published_posts(self):
        self._post("draft", 1, status=BlogPost.Status.DRAFT)
        self.assertEqual(self._block(), "")

    def test_three_newest_published_posts_in_order(self):
        for slug, days in (("a", 9), ("b", 1), ("c", 5), ("d", 3)):
            self._post(slug, days)
        self._post("draft", 0, status=BlogPost.Status.DRAFT)
        block = self._block()
        slugs = re.findall(r'href="/blog/([a-z]+)/"', block)
        self.assertEqual(slugs, ["b", "d", "c"])
        self.assertIn("vd-latest__grid--n3", block)
        self.assertEqual(block.count("vd-post--lead"), 1)

    def test_post_without_date_does_not_take_the_lead(self):
        self._post("old", 30)
        undated = self._post("undated", 0)
        BlogPost.objects.filter(pk=undated.pk).update(published_at=None)
        slugs = re.findall(r'href="/blog/([a-z]+)/"', self._block())
        self.assertEqual(slugs, ["old", "undated"])
        self.assertIn("vd-latest__grid--n2", self._block())

    def test_reading_time_cover_fallback_and_english(self):
        self._post("a", 1, cover_image_url="/static/og/fallback.png", cover_image_alt_uk="Сорочка")
        self._post("b", 2)
        block = self._block()
        self.assertIn("2 хв читання", block)
        self.assertIn('alt="Сорочка"', block)
        self.assertIn("vd-post__media--empty", block)
        self.assertIn('loading="lazy"', block)
        en = self._block("/en/")
        self.assertIn("Latest articles", en)
        self.assertIn("min read", en)
        self.assertIn("Article a", en)
        self.assertIn('href="/en/blog/a/"', en)

    def test_home_query_count_does_not_grow_with_posts(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self._post("a", 1)
        self.client.get("/")
        with CaptureQueriesContext(connection) as one:
            self.client.get("/")
        for slug, days in (("b", 2), ("c", 3), ("d", 4)):
            self._post(slug, days)
        with CaptureQueriesContext(connection) as many:
            self.client.get("/")
        self.assertEqual(len(many), len(one))


class BlogMetaVsH1Tests(TestCase):
    """H1 і мета-title просувають різні варіанти ключа, тому не повторюють одне одного."""

    def test_h1_and_seo_title_differ_in_every_post(self):
        import json
        from pathlib import Path

        for entry in json.loads(Path("blog_posts.json").read_text(encoding="utf-8")):
            for lang in ("uk", "en"):
                data = entry[lang]
                with self.subTest(post=entry["slug"], lang=lang):
                    h1 = re.findall(r"[\w']+", data["title"].lower())
                    meta = re.findall(r"[\w']+", data["seo_title"].lower())
                    self.assertNotEqual(h1[:3], meta[:3])
                    self.assertLessEqual(len(set(h1) & set(meta)) / len(set(meta)), 0.7)
                    self.assertIn(data["target_keyword"].lower(), data["seo_title"].lower())
                    self.assertLessEqual(len(data["seo_title"]), 60)
                    self.assertLessEqual(len(data["seo_description"]), 155)


class BlogMetaDescriptionTests(TestCase):
    def test_description_up_to_155_chars_is_not_cut(self):
        text = " ".join(["word"] * 30) + "."
        post = BlogPost.objects.create(
            title="T",
            slug="long-description",
            category=BlogCategory.objects.create(name="C", slug="c"),
            excerpt=text,
            body="<p>x</p>",
            seo_description=text,
            status="published",
            published_at=timezone.now(),
        )
        html = self.client.get(post.get_absolute_url()).content.decode()
        self.assertIn(f'<meta name="description" content="{text}">', html)
        self.assertIn(f'<meta property="og:description" content="{text}">', html)


class RelatedPostsTests(TestCase):
    def setUp(self):
        from datetime import timedelta

        now = timezone.now()
        cat_a = BlogCategory.objects.create(name_uk="Традиції", slug="traditions")
        cat_b = BlogCategory.objects.create(name_uk="Гіди", slug="guides")

        def make(slug, category, days, body="<p>x</p>"):
            return BlogPost.objects.create(
                title_uk=slug,
                slug=slug,
                body=body,
                category=category,
                status="published",
                published_at=now - timedelta(days=days),
            )

        self.linked = make("linked", cat_b, 30)
        self.same_cat = make("same-cat", cat_a, 20)
        self.newest = make("newest", cat_b, 1)
        self.older = make("older", cat_b, 40)
        BlogPost.objects.filter(pk=make("draft-one", cat_a, 0).pk).update(status="draft")
        self.post = make("main", cat_a, 5, body='<p><a href="/blog/linked/">x</a></p>')

    def test_linked_first_then_category_then_newest(self):
        html = self.client.get("/blog/main/").content.decode()
        block = html.split('id="related-posts-title"', 1)[1]
        order = re.findall(r'href="/blog/([\w-]+)/" class="vd-post__link"', block)
        self.assertEqual(order, ["linked", "same-cat", "newest"])
        self.assertNotIn("draft-one", block)

    def test_related_posts_use_two_queries(self):
        from apps.blog.views import _related_posts

        with self.assertNumQueries(2):
            posts = _related_posts(self.post)
            [p.category.name for p in posts]


class RussianLowercaseTests(TestCase):
    """Назви, пов'язані з росією, пишемо з малої літери."""

    PATTERN = re.compile(r"\b(Москв|Москов|Росі|Петербур|Moscow|Russia|St Petersburg)\w*")

    def test_content_and_translations_use_lowercase(self):
        from pathlib import Path

        files = [Path("blog_posts.json"), Path("region_content.json")]
        files += [
            p
            for d in ("templates", "locale")
            for p in Path(d).rglob("*")
            if p.suffix in (".html", ".po")
        ]
        for path in files:
            with self.subTest(path=str(path)):
                found = self.PATTERN.findall(path.read_text(encoding="utf-8"))
                self.assertEqual(found, [])


class BlogSectionTests(TestCase):
    """Розділи блогу з власною адресою замість фільтра ?category=."""

    @classmethod
    def setUpTestData(cls):
        cls.category = BlogCategory.objects.create(
            name_uk="Історія", name_en="History", slug="history"
        )
        other = BlogCategory.objects.create(name_uk="Гіди", name_en="Guides", slug="guides")
        for i, cat in enumerate([cls.category, cls.category, other]):
            BlogPost.objects.create(
                title_uk=f"Стаття {i}",
                title_en=f"Post {i}",
                slug=f"p-{i}",
                category=cat,
                body="<p>Текст</p>",
                body_en="<p>Text</p>",
                status=BlogPost.Status.PUBLISHED,
                published_at=timezone.now(),
            )

    def test_page_lists_only_its_posts_in_both_languages(self):
        from .sections import SECTIONS

        for lang, prefix in (("uk", ""), ("en", "/en")):
            html = self.client.get(f"{prefix}/blog/category/history/").content.decode()
            self.assertIn(SECTIONS["history"][lang]["h1"], html)
            self.assertIn("/blog/p-0/", html)
            self.assertNotIn("/blog/p-2/", html)
            self.assertIn("index, follow", html)
        self.assertEqual(self.client.get("/blog/category/guides/").status_code, 404)
        self.assertEqual(self.client.get("/blog/category/history/?page=9").status_code, 404)

    def test_old_filter_redirects_and_is_not_linked(self):
        response = self.client.get("/blog/?category=history")
        self.assertRedirects(response, "/blog/category/history/", status_code=301)
        for url in ("/blog/p-0/", "/blog/p-2/", "/blog/"):
            self.assertNotIn("?category=", self.client.get(url).content.decode())
        self.assertIn("/blog/category/history/", self.client.get("/blog/p-0/").content.decode())

    def test_snippets_fit_and_sitemap_has_sections(self):
        from .sections import SECTIONS

        for texts in SECTIONS.values():
            for lang, limit in (("uk", 155), ("en", 158)):
                self.assertLessEqual(len(texts[lang]["title"]), 60)
                self.assertLessEqual(len(texts[lang]["description"]), limit)
                self.assertNotEqual(texts[lang]["title"], texts[lang]["h1"])
        self.assertIn("/blog/category/history/", self.client.get("/sitemap.xml").content.decode())

    def test_heading_goes_before_cover(self):
        post = BlogPost.objects.get(slug="p-0")
        post.cover_image_url = "https://vyshyvankadaily.live/static/og/fallback.png"
        post.save()
        html = self.client.get("/blog/p-0/").content.decode()
        self.assertLess(html.index("<h1>"), html.index('class="vd-article-cover"'))


class ArticleFilmTests(TestCase):
    """Вікно програвача є лише там, де в статті є відео."""

    def _post(self, slug, body):
        category = BlogCategory.objects.create(name="Традиції", slug=slug)
        return BlogPost.objects.create(
            title=slug,
            slug=slug,
            body=body,
            category=category,
            status=BlogPost.Status.PUBLISHED,
            published_at=timezone.now(),
        )

    def test_dialog_only_with_video(self):
        film = self._post(
            "z-video",
            '<figure><a href="https://www.youtube.com/watch?v=x0KBVODU7Q4">кадр</a></figure>',
        )
        plain = self._post("bez-video", "<p>Лише текст.</p>")
        self.assertContains(self.client.get(film.get_absolute_url()), "vd-film__dialog")
        self.assertNotContains(self.client.get(plain.get_absolute_url()), 'vd-film__dialog"')
