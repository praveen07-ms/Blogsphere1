from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import Category, Post


def published_posts():
    """Base queryset for everything the public may see."""
    return (
        Post.objects.filter(status=Post.Status.PUBLISHED)
        .select_related("author__profile", "category")
        .annotate(comment_count=Count("comments", distinct=True))
    )


def apply_search(queryset, query):
    """Every word typed must appear in the title, excerpt or content."""
    for term in query.split():
        queryset = queryset.filter(Q(title__icontains=term) | Q(content__icontains=term) | Q(excerpt__icontains=term))
    return queryset


def home(request):
    posts = published_posts()
    featured = list(posts.filter(is_featured=True).order_by("-published_at")[:3])
    if not featured:  # fall back to the newest articles so the section is never empty
        featured = list(posts.order_by("-published_at")[:3])
    popular = posts.order_by("-views", "-published_at")[:5]
    page_obj = Paginator(posts.order_by("-published_at"), 9).get_page(request.GET.get("page"))
    context = {
        "featured": featured,
        "popular": popular,
        "page_obj": page_obj,
        "total_posts": page_obj.paginator.count,
    }
    return render(request, "home.html", context)


def post_list(request):
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    posts = published_posts()
    active_category = None
    if category_slug:
        active_category = Category.objects.filter(slug=category_slug).first()
        posts = posts.filter(category=active_category) if active_category else posts.none()
    if query:
        posts = apply_search(posts, query)
    page_obj = Paginator(posts.order_by("-published_at"), 9).get_page(request.GET.get("page"))
    return render(
        request,
        "blogs/post_list.html",
        {"page_obj": page_obj, "query": query, "active_category": active_category, "category_slug": category_slug},
    )


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("author__profile", "category"), slug=slug)
    can_manage = request.user.is_authenticated and (request.user == post.author or request.user.is_staff)
    if not post.is_published and not can_manage:
        raise Http404("Post not found.")
    if post.is_published and request.user != post.author:
        Post.objects.filter(pk=post.pk).update(views=F("views") + 1)
        post.views += 1
    related = (
        published_posts().filter(category=post.category).exclude(pk=post.pk).order_by("-published_at")[:3]
        if post.category_id
        else []
    )
    comment_total = post.comments.count()
    return render(
        request,
        "blogs/post_detail.html",
        {"post": post, "can_manage": can_manage, "related": related, "comment_total": comment_total},
    )


@login_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            if post.is_published:
                messages.success(request, "Your article has been published!")
                return redirect(post)
            messages.success(request, "Draft saved. You can publish it whenever you're ready.")
            return redirect("blogs:my_posts")
        messages.error(request, "Please correct the errors below.")
    return render(request, "blogs/post_form.html", {"form": form, "is_edit": False})


@login_required
def post_update(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_staff:
        raise PermissionDenied("Only the author can edit this post.")
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST":
        if form.is_valid():
            post = form.save()
            messages.success(request, "Your article has been updated.")
            return redirect(post) if post.is_published else redirect("blogs:my_posts")
        messages.error(request, "Please correct the errors below.")
    return render(request, "blogs/post_form.html", {"form": form, "post": post, "is_edit": True})


@login_required
def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user and not request.user.is_staff:
        raise PermissionDenied("Only the author can delete this post.")
    if request.method == "POST":
        title = post.title
        post.delete()
        messages.success(request, f"“{title}” was deleted.")
        return redirect("blogs:my_posts")
    return render(request, "blogs/post_confirm_delete.html", {"post": post})


@login_required
def my_posts(request):
    status = request.GET.get("status", "")
    query = request.GET.get("q", "").strip()
    posts = (
        Post.objects.filter(author=request.user)
        .select_related("category")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-updated_at")
    )
    counts = {
        "all": posts.count(),
        "published": posts.filter(status=Post.Status.PUBLISHED).count(),
        "draft": posts.filter(status=Post.Status.DRAFT).count(),
    }
    if status in (Post.Status.PUBLISHED, Post.Status.DRAFT):
        posts = posts.filter(status=status)
    if query:
        posts = apply_search(posts, query)
    page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))
    return render(request, "blogs/my_posts.html", {"page_obj": page_obj, "status": status, "query": query, "counts": counts})
