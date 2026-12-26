from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

admin.site.site_header = "BlogSphere Administration"
admin.site.site_title = "BlogSphere Admin"
admin.site.index_title = "Manage users, posts, categories and comments"

urlpatterns = [
    path("admin/", admin.site.urls),
    # Website (Django templates)
    path("", include("blogs.urls")),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", include("dashboard.urls")),
    # REST API
    path("api/", include("accounts.api_urls")),
    path("api/", include("blogs.api_urls")),
    path("api/", include("comments.api_urls")),
    path("api-auth/", include("rest_framework.urls")),  # login button in browsable API
]

# Uploaded images. Served by Django in production too, since there is no separate file server.
urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
