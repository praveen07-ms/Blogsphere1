from django.contrib import admin

from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("short_content", "author", "post", "is_reply", "created_at")
    list_filter = ("created_at",)
    search_fields = ("content", "author__username", "post__title")
    raw_id_fields = ("post", "author", "parent")
    list_select_related = ("author", "post")

    @admin.display(description="Comment")
    def short_content(self, obj):
        return obj.content[:60]

    @admin.display(boolean=True, description="Reply?")
    def is_reply(self, obj):
        return obj.parent_id is not None
