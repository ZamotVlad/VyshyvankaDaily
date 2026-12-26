"""Анонімний лічильник завантажень: файл, місяць, кількість - без даних про людей."""

import re
from functools import cache
from pathlib import Path

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from .models import DownloadCounter

PATTERNS = (
    "schemes/fony/*.jpg",
    "schemes/fony/*.png",
    "blog/*/*.pptx",
    "tattoo/*.svg",
    "calendar/*.pdf",
    "calendar/*-*.jpg",
)
HASH = re.compile(r"\.[0-9a-f]{12}(?=\.\w+$)")


@cache
def allowed_files():
    """Рахуємо лише файли, які справді є на сайті, - чужі назви в базу не потраплять."""
    root = Path(settings.BASE_DIR) / "static"
    return frozenset(
        path.relative_to(root).as_posix() for mask in PATTERNS for path in root.glob(mask)
    )


def file_key(url):
    """/static/schemes/fony/x.0123456789ab.jpg -> schemes/fony/x.jpg"""
    _, found, name = url.partition(settings.STATIC_URL)
    name = HASH.sub("", name)
    return name if found and name in allowed_files() else None


def count(name):
    row = {"file": name, "month": timezone.localdate().replace(day=1)}
    rows = DownloadCounter.objects.filter(**row)
    if rows.update(total=F("total") + 1):
        return
    try:
        with transaction.atomic():
            DownloadCounter.objects.create(total=1, **row)
    except IntegrityError:
        rows.update(total=F("total") + 1)


# Без CSRF: sendBeacon не надсилає заголовків, а запит нічого не змінює для людини.
@csrf_exempt
@require_POST
@ratelimit(key="ip", rate="60/h", method="POST", block=True)
def download_view(request):
    if request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":
        return HttpResponse(status=403)
    name = file_key(request.POST.get("file", "")[:300])
    if not name:
        return HttpResponse(status=400)
    count(name)
    return HttpResponse(status=204)
