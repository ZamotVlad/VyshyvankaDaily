from datetime import date

from django.contrib.sitemaps import Sitemap
from django.db.models import Max
from django.urls import reverse
from django.utils import timezone

from apps.blog.models import Author, BlogPost
from apps.blog.sections import SECTIONS
from apps.pages.models import FAQItem
from apps.patterns.models import Region
from apps.patterns.services.symbols import data as symbols_data

# Коли сторінка востаннє змінилась по суті (текст, можливості), а не оформленням.
# Змінюєш зміст - онови дату.
UPDATED = {
    "patterns:region_list": date(2026, 12, 27),
    "blog:list": date(2026, 12, 23),
    "blog:section": date(2026, 12, 23),
    "pages:about": date(2026, 12, 26),
    "pages:sources": date(2026, 12, 23),
    "pages:faq": date(2026, 12, 13),
    "pages:contact": date(2026, 10, 19),
    "pages:terms": date(2026, 12, 23),
    "pages:privacy": date(2026, 12, 25),
    "blog:propose": date(2026, 10, 19),
    "games:list": date(2026, 12, 11),
    "games:nytka": date(2026, 12, 23),
    "games:game": date(2026, 12, 23),
    "schemes:tool": date(2026, 12, 27),
    "schemes:uzory": date(2026, 12, 27),
    "schemes:fony": date(2026, 12, 27),
    "birthday:index": date(2026, 12, 22),
    "tattoo": date(2026, 12, 27),
    "calendar": date(2026, 12, 27),
    "name": date(2026, 12, 27),
    "pages:support": date(2026, 12, 9),
    "patterns:photos": date(2026, 12, 23),
    "patterns:strii": date(2027, 1, 2),
    "patterns:films": date(2026, 12, 29),
}


class ImageSitemapMixin:
    """Додає до запису sitemap фото (image sitemap) з image_urls(obj)."""

    def _urls(self, page, protocol, domain):
        urls = super()._urls(page, protocol, domain)
        for url in urls:
            obj = url["item"][0] if isinstance(url["item"], tuple) else url["item"]
            url["images"] = [
                src if src.startswith("http") else f"{protocol}://{domain}{src}"
                for src in self.image_urls(obj)
            ]
        return urls


class RegionSitemap(ImageSitemapMixin, Sitemap):
    """27 сторінок регіонів - основний SEO-хаб проєкту."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return Region.objects.verified().prefetch_related("photos").order_by("name")

    def location(self, obj):
        return reverse("patterns:region_detail", args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at

    def image_urls(self, obj):
        # Лише справжні фото з адмінки, без згенерованих орнаментів
        return [photo.image_url for photo in obj.photos.all() if photo.is_active]


class BlogPostSitemap(ImageSitemapMixin, Sitemap):
    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED).order_by("-published_at")

    def get_languages_for_item(self, item):
        # Без англійського тексту EN-версія статті не індексується
        return [code for code in self._languages() if code != "en" or item.has_english]

    def location(self, obj):
        return reverse("blog:detail", args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at

    def image_urls(self, obj):
        return obj.image_urls


class AuthorSitemap(Sitemap):
    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return Author.objects.order_by("name")

    def location(self, obj):
        return reverse("blog:author_detail", args=[obj.slug])

    def lastmod(self, obj):
        return obj.updated_at


class BlogSectionSitemap(Sitemap):
    """Розділи блогу з власною адресою."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return list(SECTIONS)

    def location(self, slug):
        return reverse("blog:section", args=[slug])

    def lastmod(self, slug):
        posts = BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED, category__slug=slug)
        latest = posts.aggregate(value=Max("published_at"))["value"]
        return max(filter(None, [UPDATED["blog:section"], latest and timezone.localdate(latest)]))


class RegionSchemeSitemap(Sitemap):
    """Схеми вишивки регіонів."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return Region.objects.verified().exclude(slug__startswith="test").order_by("name")

    def location(self, obj):
        return reverse("schemes:region", args=[obj.slug])

    def lastmod(self, obj):
        return UPDATED["schemes:tool"]


class UzorySitemap(ImageSitemapMixin, Sitemap):
    """Узори, фони й старовинні фото разом із картинками."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return [
            "schemes:uzory",
            "schemes:fony",
            "patterns:photos",
            "patterns:films",
            "patterns:strii",
            "tattoo",
            "calendar",
        ]

    def lastmod(self, item):
        return UPDATED[item]

    def location(self, item):
        return reverse(item)

    def image_urls(self, item):
        from django.templatetags.static import static

        from apps.patterns.services.films import films
        from apps.patterns.services.photos import image_path as photo_path
        from apps.patterns.services.photos import photos
        from apps.patterns.services.strii import data as strii_data
        from apps.patterns.services.strii import detail_path, figure_path
        from apps.schemes.calendar_page import months
        from apps.schemes.fony import FONY, cards, fon_path, png_paths
        from apps.schemes.tattoo import SKETCHES, thumb_path
        from apps.schemes.uzory import SPECS, image_path

        if item == "patterns:strii":
            crops = [detail_path(i["id"]) for i in strii_data()["items"]]
            return [static(path) for path in [figure_path(), *crops]]
        if item == "patterns:photos":
            return [static(photo_path(p["slug"])) for p in photos()]
        if item == "patterns:films":
            return [row["big"] for f in films("uk") for row in (f["poster"], *f["rows"])]
        if item == "calendar":
            return [page["file"] for page in months("uk")]
        if item == "tattoo":
            return [static(thumb_path(slug)) for slug in SKETCHES]
        if item == "schemes:fony":
            fony = [static(fon_path(slug, fmt)) for slug, _, formats in FONY for fmt in formats]
            fony += [static(f"{path}.png") for path, _ in png_paths()]
            return fony + [c["file"] for c in cards("uk")]
        return [static(image_path(slug)) for slug in SPECS]


class GameSitemap(Sitemap):
    """Ігри, крім «Нитки» (вона в StaticViewSitemap)."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        from apps.games.catalog import GAMES

        return list(GAMES)

    def location(self, item):
        return reverse("games:game", args=[item])

    def lastmod(self, item):
        return UPDATED["games:game"]


class StaticViewSitemap(Sitemap):
    """Сторінки без моделі - фіксований список іменованих URL."""

    i18n = True
    alternates = True
    x_default = True

    def items(self):
        return [
            "patterns:home",
            "patterns:region_list",
            "patterns:symbols",
            "blog:list",
            "pages:about",
            "pages:sources",
            "pages:faq",
            "pages:contact",
            "pages:terms",
            "pages:privacy",
            "blog:propose",
            "games:list",
            "games:nytka",
            "schemes:tool",
            "birthday:index",
            "name",
            "pages:support",
        ]

    def location(self, item):
        return reverse(item)

    def lastmod(self, item):
        if item == "patterns:home":  # новий орнамент щодня
            return timezone.localdate()
        if item == "patterns:symbols":
            return date.fromisoformat(symbols_data()["date_modified"])
        # Каталоги оновлюються разом із тим, що в них зібрано
        source = {
            "patterns:region_list": (Region.objects.verified(), "updated_at"),
            "blog:list": (
                BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED),
                "published_at",
            ),
            "pages:faq": (FAQItem.objects.all(), "updated_at"),
        }.get(item)
        latest = source and source[0].aggregate(value=Max(source[1]))["value"]
        return max(filter(None, [UPDATED.get(item), latest and timezone.localdate(latest)]))


SITEMAPS = {
    "regions": RegionSitemap,
    "blog": BlogPostSitemap,
    "blog_sections": BlogSectionSitemap,
    "static": StaticViewSitemap,
    "authors": AuthorSitemap,
    "schemes": RegionSchemeSitemap,
    "uzory": UzorySitemap,
    "games": GameSitemap,
}
