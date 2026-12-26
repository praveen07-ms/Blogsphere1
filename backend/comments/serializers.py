from django.urls import reverse
from rest_framework import serializers

from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    author_name = serializers.SerializerMethodField()
    author_image = serializers.SerializerMethodField()
    author_url = serializers.SerializerMethodField()
    content = serializers.CharField(max_length=2000, trim_whitespace=True)
    parent = serializers.PrimaryKeyRelatedField(queryset=Comment.objects.all(), required=False, allow_null=True)
    replies = serializers.SerializerMethodField()
    is_edited = serializers.BooleanField(read_only=True)
    can_edit = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = (
            "id", "post", "author", "author_name", "author_image", "author_url", "content", "parent",
            "replies", "is_edited", "can_edit", "created_at", "updated_at",
        )
        read_only_fields = ("post", "created_at", "updated_at")

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.get_username()

    def get_author_image(self, obj):
        try:
            image = obj.author.profile.profile_image
        except Exception:
            return None
        if not image:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(image.url) if request else image.url

    def get_author_url(self, obj):
        return reverse("accounts:profile", kwargs={"username": obj.author.username})

    def get_replies(self, obj):
        if obj.parent_id is not None:
            return []
        return CommentSerializer(obj.replies.all(), many=True, context=self.context).data

    def get_can_edit(self, obj):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        return bool(user and user.is_authenticated and (obj.author_id == user.id or user.is_staff))

    def validate_content(self, value):
        if not value.strip():
            raise serializers.ValidationError("Comment cannot be empty.")
        return value

    def validate(self, attrs):
        if self.instance is not None:
            attrs.pop("parent", None)  # a comment can't be moved to another thread
            return attrs
        parent, post = attrs.get("parent"), self.context.get("post")
        if parent is not None and post is not None:
            if parent.post_id != post.id:
                raise serializers.ValidationError({"parent": "That comment belongs to a different post."})
            if parent.parent_id is not None:
                raise serializers.ValidationError({"parent": "You can only reply to top-level comments."})
        return attrs
