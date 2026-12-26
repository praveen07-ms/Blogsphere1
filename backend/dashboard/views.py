from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render

from blogs.models import Post
from comments.models import Comment


@login_required
def dashboard(request):
    user = request.user
    my_posts = Post.objects.filter(author=user)
    comments_on_my_posts = Comment.objects.filter(post__author=user)

    stats = {
        "published": my_posts.filter(status=Post.Status.PUBLISHED).count(),
        "drafts": my_posts.filter(status=Post.Status.DRAFT).count(),
        "comments": comments_on_my_posts.exclude(author=user).count(),
        "views": sum(my_posts.values_list("views", flat=True)),
    }

    recent_posts = (
        my_posts.select_related("category")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-updated_at")[:6]
    )

    # Recent activity: latest comments on my posts + my latest post updates
    activity = []
    for c in comments_on_my_posts.exclude(author=user).select_related("author__profile", "post").order_by("-created_at")[:6]:
        activity.append({"kind": "comment", "when": c.created_at, "comment": c, "post": c.post})
    for p in my_posts.order_by("-updated_at")[:6]:
        activity.append({"kind": "post", "when": p.updated_at, "post": p})
    activity.sort(key=lambda item: item["when"], reverse=True)

    return render(request, "dashboard/dashboard.html", {"stats": stats, "recent_posts": recent_posts, "activity": activity[:8]})
