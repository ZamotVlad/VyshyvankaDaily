"""Вбудований у сторінку CSS: без окремих запитів, що блокують перший показ."""

import re
from functools import cache

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe
from django.utils.translation import get_language

from apps.core.lang import mark_ukrainian

register = template.Library()


def _minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    return re.sub(r"\s*([{};])\s*", r"\1", css).strip()


def _read(paths):
    return "".join(_minify(open(finders.find(p), encoding="utf-8").read()) for p in paths)


_cached = cache(_read)


@register.simple_tag
def inline_css(*paths):
    css = _read(paths) if settings.DEBUG else _cached(paths)
    return mark_safe(f"<style>{css}</style>")


_LOCAL_STATIC = re.compile(
    r"^(?:https?://(?:www\.)?vyshyvankadaily\.live)?/static/(?P<path>[^?#\"]+)$"
)
_SRC = re.compile(r'(src|data-full)="([^"]+)"')


@cache
def _variant(path, size):
    stem, dot, ext = path.rpartition(".")
    candidate = f"{stem}-{size}.{ext}"
    return candidate if dot and finders.find(candidate) else path


def local_static(url, size=""):
    """Адреса нашого статичного файлу -> хешована: браузер кешує її на рік.
    size - зменшена копія поруч (photo-64.webp), якщо вона є."""
    match = _LOCAL_STATIC.match(url or "")
    if not match:
        return url
    from django.templatetags.static import static

    path = _variant(match["path"], size) if size else match["path"]
    try:
        return static(path)
    except ValueError:
        return url


@cache
def _width(path):
    from PIL import Image

    with Image.open(finders.find(path)) as img:
        return img.width


@register.simple_tag
def srcset(url, *sizes):
    """srcset з менших копій (фото-400.webp), які лежать поруч з оригіналом."""
    match = _LOCAL_STATIC.match(url or "")
    if not match or not finders.find(match["path"]):
        return ""
    path = match["path"]
    items = [(size, v) for size in sizes if (v := _variant(path, size)) != path]
    if not items:
        return ""
    items.append((_width(path), path))
    return mark_safe(", ".join(f"{local_static(f'/static/{p}')} {w}w" for w, p in items))


@register.filter
def asset(url, size=""):
    return local_static(url, str(size))


@register.filter
def mark_uk(text):
    """На англійських сторінках позначає українські назви як lang="uk"."""
    html = conditional_escape(text)
    if not (get_language() or "").startswith("en"):
        return html
    return mark_safe(mark_ukrainian(html))


def hash_static_srcs(html):
    return _SRC.sub(lambda m: f'{m[1]}="{local_static(m[2])}"', html or "")
