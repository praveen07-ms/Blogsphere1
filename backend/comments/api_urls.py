from django.urls import path

from . import api_views

urlpatterns = [
    path("posts/<int:post_id>/comments/", api_views.PostCommentsAPIView.as_view(), name="api_post_comments"),
    path("comments/<int:pk>/", api_views.CommentDetailAPIView.as_view(), name="api_comment_detail"),
]
