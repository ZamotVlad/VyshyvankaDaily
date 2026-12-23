from django.urls import path

from apps.blog import views

app_name = "blog"

urlpatterns = [
    path("", views.blog_list_view, name="list"),
    path("propose/", views.guest_post_propose_view, name="propose"),
    path("category/<slug:slug>/", views.blog_section_view, name="section"),
    path("author/<slug:slug>/", views.author_detail_view, name="author_detail"),
    path("<slug:slug>/", views.blog_detail_view, name="detail"),
]
