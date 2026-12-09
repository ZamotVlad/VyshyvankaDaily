from django.urls import path

from apps.games import views

app_name = "games"

urlpatterns = [
    path("", views.game_list_view, name="list"),
    path("nytka/", views.nytka_view, name="nytka"),
]
