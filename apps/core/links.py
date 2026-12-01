"""Перевірка посилань у текстах статей і регіонів: внутрішні - локально, зовнішні - запитом."""

import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from django.conf import settings
from django.urls import Resolver404, resolve
from django.utils import translation

HREF_RE = re.compile(r'(?:href|src)="([^"#]+)')


def hrefs(html):
    return HREF_RE.findall(html or "")


def internal_problem(url, blog_slugs, region_slugs):
    """Опис проблеми з внутрішньою адресою або None, якщо все гаразд."""
    path = url.split("?")[0]
    if path.startswith("/static/"):
        file = Path(settings.BASE_DIR, path.lstrip("/"))
        return None if file.exists() else "немає файлу"
    lang = "en" if path == "/en/" or path.startswith("/en/") else "uk"
    with translation.override(lang):
        try:
            match = resolve(path)
        except Resolver404:
            return "сторінки не існує"
    slug = match.kwargs.get("slug")
    if match.view_name == "blog:detail" and slug not in blog_slugs:
        return "немає такої статті"
    if match.view_name == "patterns:region_detail" and slug not in region_slugs:
        return "немає такого регіону"
    if match.view_name == "pages:static_page":
        return "сторінки не існує"
    return None


def external_status(url, timeout=10):
    """HTTP-статус зовнішньої адреси; None, якщо не відповіла."""
    url = urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~")
    request = urllib.request.Request(url, headers={"User-Agent": "VyshyvankaDaily link check"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code
    except Exception:
        return None
