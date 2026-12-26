from django.db.models import Count, Q
from rest_framework import generics, permissions, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from .models import Category, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import CategorySerializer, PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    """
    list:     GET    /api/posts/            (?search= ?category=<slug|id> ?author=<username> ?mine=1 ?status=)
    create:   POST   /api/posts/
    retrieve: GET    /api/posts/<id>/
    update:   PUT    /api/posts/<id>/       (author only)
    partial:  PATCH  /api/posts/<id>/       (author only)
    destroy:  DELETE /api/posts/<id>/       (author only)
    """

    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    parser_classes = [JSONParser, MultiPartParser, FormParser]  # multipart = image uploads

    def get_queryset(self):
        user = self.request.user
        queryset = Post.objects.select_related("author", "category").annotate(
            comment_count=Count("comments", distinct=True)
        )
        # Drafts are private: visible only to their author (and staff).
        if user.is_authenticated and user.is_staff:
            pass
        elif user.is_authenticated:
            queryset = queryset.filter(Q(status=Post.Status.PUBLISHED) | Q(author=user))
        else:
            queryset = queryset.filter(status=Post.Status.PUBLISHED)

        params = self.request.query_params
        search = params.get("search", "").strip()
        for term in search.split():
            queryset = queryset.filter(Q(title__icontains=term) | Q(content__icontains=term) | Q(excerpt__icontains=term))
        category = params.get("category", "").strip()
        if category:
            condition = Q(category__slug=category)
            if category.isdigit():
                condition |= Q(category__id=int(category))
            queryset = queryset.filter(condition)
        author = params.get("author", "").strip()
        if author:
            queryset = queryset.filter(author__username=author)
        if params.get("mine") in ("1", "true", "True") and user.is_authenticated:
            queryset = queryset.filter(author=user)
            status_filter = params.get("status")
            if status_filter in (Post.Status.DRAFT, Post.Status.PUBLISHED):
                queryset = queryset.filter(status=status_filter)
            return queryset.order_by("-updated_at")
        return queryset.order_by("-published_at", "-created_at")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CategoryListAPIView(generics.ListAPIView):
    """GET /api/categories/"""

    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        return Category.objects.annotate(post_count=Count("posts", filter=Q(posts__status=Post.Status.PUBLISHED)))
