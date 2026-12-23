import json
import re
from functools import cache, lru_cache
from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext as _

from .catalog import GAMES


@cache
def _about():
    path = Path(__file__).resolve().parent / "data" / "about.json"
    return json.loads(path.read_text(encoding="utf-8"))


def about(slug):
    """Тексти під грою: справжнє ремесло, а не лише правила."""
    return _about()[slug]["en" if get_language() == "en" else "uk"]


def _nytka():
    text = _(
        "Веди голку по полотну, збирай бісер і не врізайся в нитку. "
        "Наприкінці твій слід дзеркально складається в орнамент і лягає на вишиванку."
    )
    return {
        "name": _("Нитка"),
        "alt_name": "Nytka",
        "url": reverse("games:nytka"),
        "preview": "games/nytka/preview.webp",
        "text": text,
        "description": text,
        "tags": [_("1-3 хвилини"), _("телефон і комп'ютер"), _("без реєстрації")],
    }


def _card(slug):
    g = GAMES[slug]
    en = get_language() == "en"
    a, b = g["split"][2:] if en else g["split"][:2]
    return {
        "slug": slug,
        "a": a,
        "b": b,
        "name": str(g["name"]),
        "alt_name": g["alt"],
        "url": reverse("games:game", args=[slug]),
        "preview": f"games/{slug}/preview.webp",
        "text": str(g["text"]),
        "description": str(g["meta"]),
        "tags": [_("1-3 хвилини"), _("телефон і комп'ютер"), _("без реєстрації")],
    }


def game_list_view(request):
    nytka = _nytka()
    en = get_language() == "en"
    nytka.update({"a": "Ny" if en else "Ни", "b": "tka" if en else "тка"})
    games = [nytka] + [_card(slug) for slug in GAMES]
    return render(
        request,
        "games/list.html",
        {
            "games": games,
            "breadcrumbs": [{"label": _("Ігри")}],
            "regions_url": reverse("patterns:region_list"),
            "symbols_url": reverse("patterns:symbols"),
        },
    )


def nytka_view(request):
    strings = {
        "soundOff": _("Вимкнути звук"),
        "soundOn": _("Увімкнути звук"),
        "over": _("Твій орнамент"),
        "overDone": _("Нитка закінчилась! Твій орнамент"),
        "stats": _("Бісер: {score} · хрестики: {count} · в орнаменті: {total}"),
        "cardTitle": _("Мій орнамент"),
        "cardSub": _("Вишитий у грі «Нитка» · хрестики: {total}"),
        # на картці завжди публічний домен, а не хост, з якого відкрили сторінку
        "cardUrl": "vyshyvankadaily.live" + reverse("games:nytka").rstrip("/"),
        "imgCopied": _("Картинку скопійовано. Встав її в повідомлення чи пост."),
        "copyFail": _("Цей браузер не дозволяє копіювати картинку. Натисни «Завантажити»."),
    }
    breadcrumbs = [
        {"label": _("Ігри"), "url": reverse("games:list")},
        {"label": _("Нитка")},
    ]
    context = {
        "strings": strings,
        "breadcrumbs": breadcrumbs,
        "game": _nytka(),
        "about": about("nytka"),
    }
    return render(request, "games/nytka.html", context)


@lru_cache
def _msgids(slug):
    """Рядки t("...") зі скриптів гри - їх перекладаємо для EN."""
    root = Path(settings.BASE_DIR) / "static" / "games"
    text = (root / "kit" / "kit.js").read_text() + (root / slug / f"{slug}.js").read_text()
    return sorted(set(re.findall(r'(?<![\w.$])t\("((?:[^"\\]|\\.)*)"', text)))


def _strings(slug):
    strings = {}
    if get_language() != "uk":
        strings = {m: _(m) for m in _msgids(slug)}
    strings.update(
        {
            "_sndOff": _("Вимкнути звук"),
            "_sndOn": _("Увімкнути звук"),
            "_resume": _("Продовжити"),
            "_copied": _("Картинку скопійовано. Встав її в повідомлення чи пост."),
            "_copyFail": _("Цей браузер не дозволяє копіювати картинку. Натисни «Завантажити»."),
        }
    )
    return strings


def game_view(request, slug):
    if slug not in GAMES:
        raise Http404
    g = GAMES[slug]
    game = _card(slug)
    context = {
        "g": g,
        "game": game,
        "slug": slug,
        "strings": _strings(slug),
        "about": about(slug),
        "others": [{"name": _("Нитка"), "url": reverse("games:nytka")}]
        + [_card(s) for s in GAMES if s != slug],
        "card_url": "vyshyvankadaily.live" + game["url"].rstrip("/"),
        "breadcrumbs": [
            {"label": _("Ігри"), "url": reverse("games:list")},
            {"label": game["name"]},
        ],
    }
    if len(g["link"]) == 3:
        context["link_url"] = reverse(g["link"][0], args=[g["link"][2]])
    else:
        context["link_url"] = reverse(g["link"][0])
    return render(request, "games/game.html", context)
