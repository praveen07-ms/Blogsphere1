from django.db.models import Count, Q

from .models import Category, Post


def categories(request):
    """Make categories (with published post counts) available in every template."""
    return {
        "nav_categories": Category.objects.annotate(
            post_count=Count("posts", filter=Q(posts__status=Post.Status.PUBLISHED))
        )
    }
