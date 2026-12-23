import io
from datetime import date
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.db.models import F
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from apps.patterns.models import Region

from . import names, sign
from .models import PollCounter

POLL_KEY = "accessory"
SHIRTS = Path(settings.BASE_DIR) / "static" / "birthday" / "shirts"
OG_DIR = Path(settings.BASE_DIR) / "static" / "birthday"


def _parse(value):
    try:
        day = date.fromisoformat(value)
    except ValueError:
        raise Http404 from None
    if len(value) != 10 or not sign.EPOCH <= day <= sign.LAST:
        raise Http404
    return day


def _num(n, lang):
    return f"{n:,}" if lang == "en" else f"{n:,}".replace(",", "\u00a0")


def _shirt_urls():
    return {p.stem: static(f"birthday/shirts/{p.name}") for p in sorted(SHIRTS.glob("*.webp"))}


def _regions():
    have = {p.stem for p in SHIRTS.glob("*.webp")}
    return [
        [r.slug, r.name]
        for r in Region.objects.verified().order_by("rotation_order", "pk")
        if r.slug in have
    ]


def _strings():
    return {
        "months": [
            _("січня"),
            _("лютого"),
            _("березня"),
            _("квітня"),
            _("травня"),
            _("червня"),
            _("липня"),
            _("серпня"),
            _("вересня"),
            _("жовтня"),
            _("листопада"),
            _("грудня"),
        ],
        "weekdays": [
            _("Неділя"),
            _("Понеділок"),
            _("Вівторок"),
            _("Середа"),
            _("Четвер"),
            _("П'ятниця"),
            _("Субота"),
        ],
        "threads": {
            "red": _("червоний"),
            "black": _("чорний"),
            "gold": _("золотистий"),
            "green": _("зелений"),
            "bordo": _("бордовий"),
            "blue": _("синій"),
        },
        "center": [
            _("хрест"),
            _("ромб із серцевиною"),
            _("повний ромб"),
            _("квадрат"),
            _("хрест із кутиками"),
            _("косий хрест"),
            _("восьмипроменева зірка"),
            _("квадратна рамка"),
            _("ромб із хрестиком"),
            _("квадрат із крапок"),
        ],
        "rays": [
            _("прямі промені"),
            _("промені-крапки"),
            _("промені-гілочки"),
            _("подвійні промені"),
            _("промені з ромбиком"),
            _("промені з ріжками"),
            _("короткі промені з крапкою"),
            _("промені з перекладинами"),
            _("ланцюжок ромбиків"),
            _("промені-стріли"),
        ],
        "diag": [
            _("скісні лінії"),
            _("скісні крапки"),
            _("гачки"),
            _("листочки"),
            _("кутики"),
            _("довгі скісні промені"),
            _("скісна гілка"),
            _("трійки хрестиків"),
        ],
        "frame": [
            _("без внутрішньої рамки"),
            _("пунктирна рамка"),
            _("кутики"),
            _("скошені кути"),
            _("зигзаг"),
            _("ромбики в кутах"),
            _("крапки по краях"),
            _("сходинки"),
        ],
        "partCenter": _("Серцевина: {name}"),
        "partRays": _("Промені: {name}"),
        "partDiag": _("Скісні елементи: {name}"),
        "partFrame": _("Рамка: {name}"),
        "partMedal": _("Медальйон"),
        "meanRomb": _(
            "За поясненням Вінницького обласного художнього музею, "
            "ромб - союз Сонця й Землі та родючість."
        ),
        "meanKhrest": _(
            "За поясненням Вінницького обласного художнього музею, хрест - знак гармонії й оберіг."
        ),
        "meanZirka": _(
            "Вінницький обласний художній музей пояснює зірку як оберіг від зла й хвороб."
        ),
        "txtCenter": _("Простий геометричний елемент, з яких складаються орнаменти хрестиком."),
        "txtRays": _(
            "Розходяться на чотири сторони, тому знак симетричний на 8 сторін, "
            "як восьмикутна розета."
        ),
        "txtDiag": _("Лежать на діагоналях між променями й роблять розету зіркою."),
        "txtFrameNone": _("Без внутрішньої рамки розета легша й відкритіша."),
        "txtFrame": _("Тримає розету, як бордюр тримає вишивку на сорочці."),
        "txtMedal": _("Восьмикутна облямівка однакова в усіх знаках: за нею знак легко впізнати."),
        "kicker": _("Знак № {n} з {total}"),
        "dayVyshyvanka": _("Третій четвер травня: тепер у цей день - День вишиванки"),
        "dayIndependence1991": _("Цього дня проголошено незалежність України"),
        "dayIndependence": _("День Незалежності України"),
        "regionNote": _("{weekday} · обери регіон вишиванки"),
        "shirtAlt": _("Вишиванка: {region}, знак дня народження на пазусі й комірі"),
        "copied": _("Посилання скопійовано"),
        "copyFail": _("Не вдалося скопіювати, ось посилання:"),
        "imgCopied": _("Картинку скопійовано"),
        "imgCopyFail": _("Браузер не дав скопіювати картинку - завантаж її кнопкою поруч."),
        "cardKicker": _("МІЙ ЗНАК ДНЯ НАРОДЖЕННЯ"),
        "cardKickerGift": _("ЗНАК ДНЯ НАРОДЖЕННЯ"),
        "cardNumber": _("знак № {n} з {total}"),
        "cardUnique": _("такого знака немає в жодного іншого дня"),
        "cardRegion": _("вишиванка: {region}"),
        "pollYes": _("Дякуємо! Якщо таких відповідей буде багато, зробимо."),
        "pollNo": _("Дякуємо за відповідь!"),
        "file": _("znak-dnia-narodzhennia"),
        "noStore": _("Браузер не дозволив передати орнамент у схеми."),
        "site": "vyshyvankadaily.live",
    }


def birthday_view(request, day=None):
    chosen = _parse(day) if day else None
    shown = chosen or timezone.localdate()
    if not sign.EPOCH <= shown <= sign.LAST:
        shown = date(2000, 1, 1)
    lang = get_language()
    prefix = "/en" if lang == "en" else ""
    context = {
        "chosen": chosen,
        "shown": shown,
        "number": _num(sign.number(shown), lang),
        "total": _num(sign.DAYS_TOTAL, lang),
        "combos": _num(sign.TOTAL, lang),
        "years": range(sign.LAST.year, sign.EPOCH.year - 1, -1),
        "regions": _regions(),
        "strings": _strings(),
        "init": {
            "y": shown.year,
            "m": shown.month,
            "d": shown.day,
            "chosen": bool(chosen),
            "shirts": _shirt_urls(),
            "path": f"{prefix}/birthday/",
            "schemes": reverse("schemes:tool"),
            "lang": lang,
        },
        "index_url": request.build_absolute_uri(reverse("birthday:index")),
        "breadcrumbs": [{"label": _("Знак дня народження")}],
    }
    if chosen:
        context["canonical_url"] = context["index_url"]
    response = render(request, "birthday/index.html", context)
    if chosen:
        response["X-Robots-Tag"] = "noindex, follow"
    return response


def _name_strings():
    keys = ("noStore", "threads", "copied", "copyFail", "imgCopied", "imgCopyFail", "site")
    common = _strings()
    return {k: common[k] for k in keys} | {
        "empty": _("Впиши ім'я українськими або латинськими літерами."),
        "odd": _("Знаки, яких немає в абетці, пропущено."),
        "letterAlt": _("Мотив літери {l}"),
        "bandAlt": _("Орнамент хрестиком з іменем {name}"),
        "shirtAlt": _("Вишиванка з іменем на пазусі: {region}"),
        "info": _(
            "Схема {w} × {h} клітинок, {n} хрестиків. На канві Aida 14 це приблизно {cw} × {ch} см."
        ),
        "orderSquare": _(
            "Перша літера в центрі, далі кільцями: від середини сторони до кута. "
            "Кожна повторена на всі сторони."
        ),
        "orderSign": _(
            "У центрі знак дати. Перша літера над ним і з боків, далі кільцями: "
            "від середини сторони до кута."
        ),
        "orderBand": _("Літери йдуть від середини до країв, однаково в обидва боки."),
        "cardKicker": _("ІМ'Я У ВИШИВАНЦІ"),
        "file": _("imia-u-vyshyvantsi"),
    }


def name_view(request):
    lang = "en" if get_language() == "en" else "uk"
    context = {
        "regions": _regions(),
        "max": names.MAX_LETTERS,
        "abc": {
            "letters": names.LETTERS,
            "masks": names.MASKS,
            "latin": names.LATIN,
            "max": names.MAX_LETTERS,
        },
        "strings": _name_strings(),
        "init": {
            "shirts": _shirt_urls(),
            "path": reverse("name"),
            "schemes": reverse("schemes:tool"),
            "lang": lang,
        },
        "examples": {
            "uk": ["Олександр", "Марія", "Андрій", "Злата", "Воля", "Мама"],
            "en": ["Oliver", "Sofia", "James", "Freedom", "Mama"],
        }[lang],
        "og_image": static(f"birthday/og-name-{lang}.png"),
        "breadcrumbs": [{"label": _("Ім'я у вишиванці")}],
    }
    return render(request, "birthday/name.html", context)


def go_view(request):
    """Форма без JS (блок на головній): ?d=&m=&y= -> сторінка дати."""
    try:
        day = date(int(request.GET["y"]), int(request.GET["m"]), int(request.GET["d"]))
    except (KeyError, ValueError, TypeError):
        return redirect("birthday:index")
    if not sign.EPOCH <= day <= sign.LAST:
        return redirect("birthday:index")
    return redirect("birthday:date", day=day.isoformat())


@lru_cache(maxsize=32)
def _og_png(iso: str, lang: str) -> bytes:
    from PIL import Image, ImageDraw

    day = date.fromisoformat(iso)
    g = sign.grid(sign.parts(day))
    base = Image.open(OG_DIR / f"og-base-{lang}.png").convert("RGB")
    draw = ImageDraw.Draw(base)
    cx, cy, s = 315, 315, 19
    x0, y0 = cx - 21 * s / 2, cy - 21 * s / 2
    for r, row in enumerate(g):
        for c, col in enumerate(row):
            if not col:
                continue
            X, Y, p = x0 + c * s, y0 + r * s, s * 0.17
            rgb = tuple(int(col[i : i + 2], 16) for i in (1, 3, 5))
            dark = tuple(int(v * 0.72) for v in rgb)
            draw.line((X + s - p, Y + p, X + p, Y + s - p), fill=dark, width=6)
            draw.line((X + p, Y + p, X + s - p, Y + s - p), fill=rgb, width=6)
    buf = io.BytesIO()
    base.save(buf, "PNG", optimize=True)
    return buf.getvalue()


@ratelimit(key="ip", rate="120/m", block=True)
def og_view(request, day):
    lang = "en" if get_language() == "en" else "uk"
    response = HttpResponse(_og_png(_parse(day).isoformat(), lang), content_type="image/png")
    response["Cache-Control"] = "public, max-age=604800"
    response["X-Robots-Tag"] = "noindex"
    return response


@require_POST
@ratelimit(key="ip", rate="10/h", method="POST", block=True)
def poll_view(request):
    answer = request.POST.get("answer")
    if answer not in ("yes", "no"):
        return JsonResponse({"ok": False}, status=400)
    obj, _created = PollCounter.objects.get_or_create(key=POLL_KEY)
    PollCounter.objects.filter(pk=obj.pk).update(**{answer: F(answer) + 1})
    return JsonResponse({"ok": True})
