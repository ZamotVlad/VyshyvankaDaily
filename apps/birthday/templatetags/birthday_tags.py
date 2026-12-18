from datetime import date
from functools import lru_cache

from django import template
from django.utils.safestring import mark_safe

from apps.birthday import sign

register = template.Library()

FAN = (date(1990, 3, 14), date(1998, 5, 21), date(2004, 10, 2))


@lru_cache(maxsize=1)
def _fan():
    return "".join(
        f'<span class="vd-bday-promo__hoop">{sign.svg(sign.grid(sign.parts(d)))}</span>'
        for d in FAN
    )


@register.simple_tag
def birthday_fan():
    return mark_safe(_fan())
