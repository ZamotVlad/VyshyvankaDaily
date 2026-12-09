from django.shortcuts import render
from django.urls import reverse
from django.utils.translation import gettext as _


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


def game_list_view(request):
    games = [_nytka()]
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
        "cardSub": _("вишитий у грі «Нитка» · хрестики: {total}"),
        # на картці завжди публічний домен, а не хост, з якого відкрили сторінку
        "cardUrl": "vyshyvankadaily.live" + reverse("games:nytka").rstrip("/"),
        "imgCopied": _("Картинку скопійовано. Встав її в повідомлення чи пост."),
        "copyFail": _("Цей браузер не дозволяє копіювати картинку. Натисни «Завантажити»."),
    }
    breadcrumbs = [
        {"label": _("Ігри"), "url": reverse("games:list")},
        {"label": _("Нитка")},
    ]
    context = {"strings": strings, "breadcrumbs": breadcrumbs, "game": _nytka()}
    return render(request, "games/nytka.html", context)
