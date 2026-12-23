import html
import re

from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

register = template.Library()

_BLOCK = re.compile(r"<(?:table|figure|h[2-6]|ul|ol)\b", re.I)
_SVG_LABEL = re.compile(r'(<svg\b[^>]*?) role="img"([^>]*?) aria-label="[^"]*"')


@register.filter
def region_lead(value):
    """Вступ регіону звичайним текстом: абзаци до першої таблиці, списку чи заголовка."""
    text = strip_tags(_BLOCK.split(value or "", maxsplit=1)[0].replace("</p>", "</p> "))
    return " ".join(html.unescape(text).split())


@register.filter
def inline_pattern(svg):
    """Підпис дає обгортка мовою сторінки, тож український підпис у самому SVG зайвий."""
    return mark_safe(_SVG_LABEL.sub(r'\1\2 aria-hidden="true"', svg or "", count=1))
