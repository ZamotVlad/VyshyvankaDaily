from django.urls import path
from django.views.generic import RedirectView

from apps.patterns import views

app_name = "patterns"

urlpatterns = [
    path("", views.home_view, name="home"),
    path(
        "archive/",
        RedirectView.as_view(pattern_name="patterns:region_list", permanent=True),
    ),
    path("collection/", views.my_collection_view, name="my_collection"),
    path("pattern/<str:iso_date>.svg", views.pattern_svg_view, name="pattern_svg"),
    path("pattern/<str:iso_date>/", views.pattern_detail_view, name="pattern_detail"),
    path("pattern/<str:iso_date>/save/", views.toggle_save_view, name="toggle_save"),
    path("regions/", views.region_list_view, name="region_list"),
    path("films/", views.films_view, name="films"),
    path("photos/", views.photos_view, name="photos"),
    path("symbols/", views.symbols_view, name="symbols"),
    path("strii/poltavskyi/", views.strii_view, name="strii"),
    path("regions/<slug:slug>/", views.region_detail_view, name="region_detail"),
    path("patterns/debug/all-regions/", views.debug_all_regions_view, name="debug_all_regions"),
    path("patterns/debug/<str:iso_date>/", views.debug_pattern_view, name="debug_pattern"),
]
