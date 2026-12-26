from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db.models import Count

from .models import UserProfile

User = get_user_model()


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    extra = 0
    fields = ("profile_image", "bio", "show_email")


class UserAdmin(BaseUserAdmin):
    inlines = [UserProfileInline]
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "is_active", "date_joined", "post_count")
    list_filter = ("is_staff", "is_active", "date_joined")

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_posts=Count("posts", distinct=True))

    @admin.display(description="Posts", ordering="_posts")
    def post_count(self, obj):
        return obj._posts


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "show_email", "created_at")
    search_fields = ("user__username", "user__email", "bio")
    raw_id_fields = ("user",)
