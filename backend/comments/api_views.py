from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions

from blogs.models import Post
from blogs.permissions import IsAuthorOrReadOnly

from .models import Comment
from .serializers import CommentSerializer


def comments_with_authors():
    return Comment.objects.select_related("author__profile")


class PostCommentsAPIView(generics.ListCreateAPIView):
    """
    GET  /api/posts/<id>/comments/ – threaded comments (top-level + replies)
    POST /api/posts/<id>/comments/ – add a comment (login required)
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = None

    def get_post(self):
        if not hasattr(self, "_post"):
            user = self.request.user
            visible = Q(status=Post.Status.PUBLISHED)
            if user.is_authenticated:
                visible |= Q(author=user)
                if user.is_staff:
                    visible = Q()
            self._post = get_object_or_404(Post.objects.filter(visible), pk=self.kwargs["post_id"])
        return self._post

    def get_queryset(self):
        replies = Prefetch("replies", queryset=comments_with_authors())
        return comments_with_authors().filter(post=self.get_post(), parent__isnull=True).prefetch_related(replies)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.method == "POST":
            context["post"] = self.get_post()
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.get_post())


class CommentDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE /api/comments/<id>/ – only the author (or staff) can change or delete."""

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        queryset = comments_with_authors().select_related("post")
        if user.is_authenticated and user.is_staff:
            return queryset
        visible = Q(post__status=Post.Status.PUBLISHED)
        if user.is_authenticated:
            visible |= Q(post__author=user)
        return queryset.filter(visible)
