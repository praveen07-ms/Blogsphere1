from rest_framework import serializers

from accounts.validators import validate_image_size

from .models import Category, Post


class CategorySerializer(serializers.ModelSerializer):
    post_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "post_count")


class PostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    author_name = serializers.SerializerMethodField()
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), required=False, allow_null=True)
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)
    cover_image = serializers.ImageField(required=False, allow_null=True, validators=[validate_image_size])
    comment_count = serializers.SerializerMethodField()
    reading_time = serializers.IntegerField(read_only=True)
    url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = (
            "id", "author", "author_name", "category", "category_name", "title", "slug", "excerpt",
            "content", "cover_image", "status", "is_featured", "views", "reading_time", "comment_count",
            "url", "created_at", "updated_at", "published_at",
        )
        read_only_fields = ("slug", "is_featured", "views", "created_at", "updated_at", "published_at")

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.get_username()

    def get_comment_count(self, obj):
        annotated = getattr(obj, "comment_count", None)
        return annotated if annotated is not None else obj.comments.count()

    def get_url(self, obj):
        request = self.context.get("request")
        path = obj.get_absolute_url()
        return request.build_absolute_uri(path) if request else path

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("Title must be at least 5 characters long.")
        return value

    def validate_content(self, value):
        value = value.strip()
        if len(value) < 20:
            raise serializers.ValidationError("Article content must be at least 20 characters long.")
        return value
