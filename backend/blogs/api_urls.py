from django.urls import path
from rest_framework.routers import SimpleRouter

from . import api_views

router = SimpleRouter()
router.register("posts", api_views.PostViewSet, basename="api-post")

urlpatterns = [
    path("categories/", api_views.CategoryListAPIView.as_view(), name="api_categories"),
] + router.urls
