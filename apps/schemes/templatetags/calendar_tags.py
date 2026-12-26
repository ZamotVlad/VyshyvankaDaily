from django import template
from django.utils.translation import get_language

from apps.schemes import calendar_page

register = template.Library()


@register.inclusion_tag("includes/calendar_promo.html")
def calendar_promo():
    """Календар на головній: три сторінки віялом, назва й завантаження."""
    lang = "en" if get_language() == "en" else "uk"
    pages = calendar_page.months(lang)
    return {
        "p": calendar_page.data()[lang]["promo"],
        "fan": [pages[4], pages[9], pages[0]],
        "full": calendar_page.pdf(lang, "full"),
    }
