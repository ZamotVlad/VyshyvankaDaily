from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext as _

from apps.blog.models import BlogPost
from apps.patterns.models import Region

from . import calendar_page
from .fony import STICKERS_URL, fony, pngs, ramky, stickers
from .fony import cards as fony_cards
from .fony import data as fony_data
from .seo import (
    ARTICLES,
    PHRASES,
    neighbours,
    parts_summary,
    region_texts,
    seo_texts,
    summary_text,
)
from .services import last_date_for_region, parts_for_date
from .tattoo import data as tattoo_data
from .tattoo import sketches
from .uzory import PALETTES, cards, data, thread_map


def _regions():
    lang = get_language()
    return [
        {"slug": r.slug, "name": r.name, "anchor": _anchor(r, lang)}
        for r in Region.objects.verified().order_by("name_uk")
        if not r.slug.startswith("test")
    ]


def _anchor(region, lang):
    uk, en = PHRASES.get(region.slug, (None, None))
    if not uk:
        return region.name
    return f"{en} vyshyvanka pattern" if lang == "en" else f"Схема {uk}"


def _payload(day, region):
    slug, parts = parts_for_date(day)
    return {"date": day.isoformat(), "region": region.name, "slug": slug, "parts": parts}


def _strings():
    return {
        "parts": {"pazukha": _("Пазуха"), "ustavka": _("Уставка рукава"), "cuff": _("Манжет")},
        "crosses": _("хрест."),
        "skein": _("мотка"),
        "empty": _("Тут з'являться нитки, щойно на схемі буде хоч один хрестик."),
        "remove": _("Не вишивати цей колір"),
        "sizeTitle": _("Розмір вишивки"),
        "fabricCut": _("Відріз канви"),
        "strands": _("Ниток муліне в голці"),
        "needle": _("Голка"),
        "hoop": _("П'яльця"),
        "hoopFrom": _("від {n} см"),
        "hoopNone": _("рамка або переставляти п'яльця"),
        "cm": _("см"),
        "colors": _("Кольорів"),
        "stitchesTotal": _("Хрестиків"),
        "legend": _("Нитки"),
        "materials": _("Матеріали"),
        "map": _("Карта сторінок"),
        "disclaimer": _(
            "Номери ниток DMC наведено для зручності, кольори - найближчі відтінки. "
            "VyshyvankaDaily не пов'язаний з DMC."
        ),
        "credit": _("Таблиця кольорів: dmc © Sharla Gelfand, MIT"),
        "pdfTitle": _("Схема для вишивки хрестиком"),
        "pdfInfo": _(
            "У PDF: обкладинка з прев'ю й матеріалами, легенда ниток з мотками "
            "і {n} стор. схеми A4 з нумерацією."
        ),
        "pdfBusy": _("Готуємо PDF…"),
        "even": _("Рівномірка"),
        "editStart": _("Редагувати схему"),
        "editStop": _("Закінчити редагування"),
        "symbol": _("Символ"),
        "name": _("Назва"),
        "skeinsHead": _("Мотків"),
        "skeinNote": _(
            "Мотки пораховано для муліне DMC (8 м, 6 ниток) з запасом 15% на закріплення."
        ),
        "pageRange": _("Стовпці {c1}-{c2}, рядки {r1}-{r2}"),
        "site": "vyshyvankadaily.live",
    }


def scheme_tool_view(request):
    today = timezone.localdate()
    region_slug, _parts = parts_for_date(today)
    region = Region.objects.get(slug=region_slug)
    context = {
        "data": _payload(today, region),
        "regions": _regions(),
        "strings": _strings(),
        "preselect": "day",
        "breadcrumbs": [{"label": _("Схеми для вишивки")}],
        "today_region": region,
    }
    return render(request, "schemes/tool.html", context)


def region_scheme_view(request, slug):
    region = get_object_or_404(Region, slug=slug)
    lang = "en" if get_language() == "en" else "uk"
    day = last_date_for_region(region, timezone.localdate())
    summary = parts_summary(parts_for_date(day)[1])
    regions = _regions()
    near = neighbours(slug)
    context = {
        "data": _payload(day, region),
        "regions": regions,
        "near": sorted(
            (r for r in regions if r["slug"] in near), key=lambda r: near.index(r["slug"])
        ),
        "text": region_texts().get(slug, {}).get(lang),
        "summary_text": summary_text(summary, lang),
        "article": BlogPost.objects.filter(
            status=BlogPost.Status.PUBLISHED, slug=ARTICLES.get(slug)
        ).first(),
        "strings": _strings(),
        "preselect": "region",
        "region": region,
        "seo": seo_texts(region, lang),
        "day": day,
        "summary": summary,
        "breadcrumbs": [
            {"label": _("Схеми для вишивки"), "url": reverse("schemes:tool")},
            {"label": region.name},
        ],
    }
    return render(request, "schemes/tool.html", context)


def region_data_view(request, slug):
    region = get_object_or_404(Region, slug=slug)
    day = last_date_for_region(region, timezone.localdate())
    response = JsonResponse(_payload(day, region))
    response["Cache-Control"] = "public, max-age=3600"
    return response


def uzory_view(request):
    lang = "en" if get_language() == "en" else "uk"
    text = data()[lang]
    items = cards(lang)
    by_slug = {c["slug"]: c for c in items}
    regions = {r["slug"]: r for r in _regions()}
    threads = thread_map()
    context = {
        "t": text,
        "cards": items,
        "easy": [c for c in items if c["level"] == "easy"],
        "place_rows": [(place, [by_slug[s] for s in slugs]) for place, slugs in text["place_rows"]],
        "color_rows": [
            (
                name,
                [threads[PALETTES[pal][i]] for pal, i in codes],
                [regions[s] for s in slugs if s in regions],
            )
            for name, codes, slugs in text.get("colors_rows", [])
        ],
        "more": [(reverse(name), label) for name, label in text["more"]],
        "init": {
            "schemes": reverse("schemes:tool"),
            "palettes": PALETTES,
            "threads": threads,
            "patterns": {
                c["slug"]: {
                    "name": c["name"],
                    "grid": c["grid"],
                    "level": c["level_name"],
                    "place": c["place_name"],
                    "meaning": c["meaning"],
                    "url": c["meaning_url"],
                }
                for c in items
            },
            "t": {k: text[k] for k in ("crosses", "cm", "st", "aida", "no_store")},
        },
        "breadcrumbs": [
            {"label": text["schemes"], "url": reverse("schemes:tool")},
            {"label": text["crumb"]},
        ],
    }
    return render(request, "schemes/uzory.html", context)


def fony_view(request):
    lang = "en" if get_language() == "en" else "uk"
    text = fony_data()[lang]
    items = fony(lang)
    by_slug = {c["slug"]: c for c in items}
    context = {
        "t": text,
        "items": items,
        "ramky": ramky(lang),
        "pngs": pngs(lang),
        "cards": fony_cards(lang),
        "stickers": stickers(lang),
        "stickers_url": STICKERS_URL,
        "hero_d": by_slug["leleka"],
        "hero_p": by_slug["kit"],
        "init": [{**c, "main": c["main"]["key"]} for c in items],
        "more": [(reverse(name), label) for name, label in text["more"]],
        "breadcrumbs": [
            {"label": text["schemes"], "url": reverse("schemes:tool")},
            {"label": text["crumb"]},
        ],
    }
    return render(request, "schemes/fony.html", context)


def tattoo_view(request):
    lang = "en" if get_language() == "en" else "uk"
    text = tattoo_data()[lang]
    items = sketches(lang)
    keys = ("slug", "svg", "name", "w", "h", "min", "band", "place")
    context = {
        "t": text,
        "items": items,
        "init": {"items": [{k: c[k] for k in keys} for c in items], "t": text["js"]},
        "breadcrumbs": [{"label": text["crumb"]}],
    }
    return render(request, "schemes/tattoo.html", context)


def calendar_view(request):
    lang = "en" if get_language() == "en" else "uk"
    text = calendar_page.data()[lang]
    context = {
        "t": text,
        "year": calendar_page.data()["year"],
        "months": calendar_page.months(lang),
        "cover": calendar_page.cover(lang),
        "sheet": calendar_page.year_sheet(lang),
        "full": calendar_page.pdf(lang, "full"),
        "one": calendar_page.pdf(lang, "one"),
        "tables": [
            {
                "h": text[f"{group}_h"],
                "p": text[f"{group}_p"],
                "rows": calendar_page.holidays(lang, group),
            }
            for group in calendar_page.KINDS
        ],
        "breadcrumbs": [{"label": text["crumb"]}],
    }
    return render(request, "schemes/calendar.html", context)
