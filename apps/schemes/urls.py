from django.urls import path

from apps.schemes import views

app_name = "schemes"

urlpatterns = [
    path("", views.scheme_tool_view, name="tool"),
    path("fony/", views.fony_view, name="fony"),
    path("uzory/", views.uzory_view, name="uzory"),
    path("<slug:slug>/", views.region_scheme_view, name="region"),
    path("<slug:slug>/data.json", views.region_data_view, name="region_data"),
]
