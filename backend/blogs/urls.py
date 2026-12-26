from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    path("", views.home, name="home"),
    path("posts/", views.post_list, name="post_list"),
    path("write/", views.post_create, name="post_create"),
    path("my-posts/", views.my_posts, name="my_posts"),
    path("posts/<slug:slug>/", views.post_detail, name="post_detail"),
    path("posts/<slug:slug>/edit/", views.post_update, name="post_update"),
    path("posts/<slug:slug>/delete/", views.post_delete, name="post_delete"),
]
