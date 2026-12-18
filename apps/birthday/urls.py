from django.urls import path

from apps.birthday import views

app_name = "birthday"

urlpatterns = [
    path("", views.birthday_view, name="index"),
    path("go/", views.go_view, name="go"),
    path("poll/", views.poll_view, name="poll"),
    path("<str:day>/", views.birthday_view, name="date"),
    path("<str:day>/og.png", views.og_view, name="og"),
]
