from django.shortcuts import render
from django.urls import reverse
from django.utils.translation import gettext as _


def game_list_view(request):
    games = [
        {
            "url": reverse("games:nytka"),
            "preview": "games/nytka/preview.webp",
            "text": _(
                "Веди голку по полотну, збирай бісер і не врізайся в нитку. "
                "Наприкінці твій слід дзеркально складається в орнамент і лягає на вишиванку."
            ),
            "tags": [_("1-3 хвилини"), _("телефон і комп'ютер"), _("без реєстрації")],
        }
    ]
    return render(
        request,
        "games/list.html",
        {"games": games, "breadcrumbs": [{"label": _("Ігри")}]},
    )


def nytka_view(request):
    strings = {
        "share": _("Поділитися"),
        "soundOff": _("Вимкнути звук"),
        "soundOn": _("Увімкнути звук"),
        "done": _("Готово"),
        "over": _("Твій орнамент"),
        "overDone": _("Нитка закінчилась! Твій орнамент"),
        "stats": _("Бісер: {score} · хрестики: {count} · в орнаменті: {total}"),
        "cardTitle": _("Мій орнамент"),
        "cardSub": _("вишитий у грі «Нитка» · хрестики: {total}"),
        "cardUrl": request.get_host() + reverse("games:nytka").rstrip("/"),
        "shareText": _("Мій орнамент із гри «Нитка». Спробуй вишити свій: {url}"),
        "copied": _(
            "Посилання скопійовано. Картинку збережи довгим натисканням "
            "або правою кнопкою миші й додай до повідомлення."
        ),
        "saveHint": _("Картинку збережи довгим натисканням або правою кнопкою миші."),
    }
    breadcrumbs = [
        {"label": _("Ігри"), "url": reverse("games:list")},
        {"label": _("Нитка")},
    ]
    return render(request, "games/nytka.html", {"strings": strings, "breadcrumbs": breadcrumbs})
