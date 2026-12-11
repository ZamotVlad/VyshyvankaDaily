from django.urls import path
from django.views.generic import RedirectView

from apps.games import views

app_name = "games"

urlpatterns = [
    path("", views.game_list_view, name="list"),
    path("nytka/", views.nytka_view, name="nytka"),
    *[
        path(f"{old}/", RedirectView.as_view(pattern_name="games:list", permanent=True))
        for old in ("rozmalovka", "verstat", "herdan", "petrykivka")
    ],
    path("<slug:slug>/", views.game_view, name="game"),
]
