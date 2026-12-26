from django.contrib import admin
from django.db.models import Count

from .models import Category, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "post_count", "created_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_posts=Count("posts"))

    @admin.display(description="Posts", ordering="_posts")
    def post_count(self, obj):
        return obj._posts


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "is_featured", "views", "published_at", "created_at")
    list_filter = ("status", "is_featured", "category", "created_at", "published_at")
    list_editable = ("status", "is_featured")
    search_fields = ("title", "content", "author__username")
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ("author",)
    readonly_fields = ("views", "created_at", "updated_at", "published_at")
    list_select_related = ("author", "category")
    actions = ["publish_selected", "unpublish_selected"]

    @admin.action(description="Publish selected posts")
    def publish_selected(self, request, queryset):
        for post in queryset:  # save() so published_at is set correctly
            post.status = Post.Status.PUBLISHED
            post.save()
        self.message_user(request, f"{queryset.count()} post(s) published.")

    @admin.action(description="Move selected posts back to draft")
    def unpublish_selected(self, request, queryset):
        for post in queryset:
            post.status = Post.Status.DRAFT
            post.save()
        self.message_user(request, f"{queryset.count()} post(s) moved to draft.")
