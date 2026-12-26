from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django_ratelimit.decorators import ratelimit

from apps.birthday.views import name_view
from apps.blog.feeds import BlogFeed
from apps.core.downloads import download_view
from apps.core.sitemaps import SITEMAPS
from apps.core.views import (
    favicon,
    google_site_verification,
    indexnow_key,
    llms_full_txt,
    llms_txt,
    robots_txt,
    security_txt,
    set_language_view,
)
from apps.schemes.views import calendar_view, tattoo_view

sitemaps = SITEMAPS

admin_login = ratelimit(key="ip", rate="5/5m", method="POST", block=True)(admin.site.login)

urlpatterns = [
    path("vd/login/", admin_login, name="admin_login"),
    path("vd/", admin.site.urls),
    path("i18n/setlang/", set_language_view, name="set_language"),
    path("ckeditor5/", include("django_ckeditor_5.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("llms.txt", llms_txt, name="llms_txt"),
    path("llms-full.txt", llms_full_txt, name="llms_full_txt"),
    path("llms-full-en.txt", llms_full_txt, {"lang": "en"}, name="llms_full_en_txt"),
    re_path(r"^(?P<key>[A-Za-z0-9-]{8,128})\.txt$", indexnow_key, name="indexnow_key"),
    path(".well-known/security.txt", security_txt, name="security_txt"),
    path("favicon.ico", favicon, name="favicon"),
    path(
        "googled602211b36b6f933.html",
        google_site_verification,
        name="google_site_verification",
    ),
    path("blog/feed/", BlogFeed(), name="blog_feed"),
    path("stats/download/", download_view, name="download_count"),
]

urlpatterns += i18n_patterns(
    path("accounts/", include("allauth.urls")),
    path("blog/", include("apps.blog.urls")),
    path("", include("apps.accounts.urls")),
    path("", include("apps.patterns.urls")),
    path("games/", include("apps.games.urls")),
    path("schemes/", include("apps.schemes.urls")),
    path("birthday/", include("apps.birthday.urls")),
    path("name/", name_view, name="name"),
    path("tattoo/", tattoo_view, name="tattoo"),
    path("calendar/", calendar_view, name="calendar"),
    path("", include("apps.pages.urls")),
    prefix_default_language=False,
)

handler404 = "apps.core.views.page_not_found"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
