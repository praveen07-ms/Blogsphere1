from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import Truncator, slugify

from accounts.validators import validate_image_size


def unique_slug(instance, source, max_length=200):
    """Return a slug based on `source` that no other row of the model uses."""
    model = instance.__class__
    base = slugify(source)[:max_length] or "post"
    slug, n = base, 2
    while model.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
        suffix = f"-{n}"
        slug = f"{base[: max_length - len(suffix)]}{suffix}"
        n += 1
    return slug


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name, 100)
        super().save(*args, **kwargs)


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
    # Deleting a category must not delete the articles inside it.
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts")
    title = models.CharField(max_length=200, validators=[MinLengthValidator(5)])
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    excerpt = models.CharField(max_length=300, blank=True, help_text="Short summary shown on cards. Auto-generated if empty.")
    content = models.TextField(validators=[MinLengthValidator(20)])
    cover_image = models.ImageField(upload_to="posts/", blank=True, null=True, validators=[validate_image_size])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    is_featured = models.BooleanField(default=False, help_text="Show in the homepage 'Featured' section.")
    views = models.PositiveIntegerField(default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["status", "-published_at"], name="post_status_pub_idx"),
            models.Index(fields=["author", "status"], name="post_author_status_idx"),
            models.Index(fields=["-views"], name="post_views_idx"),
        ]

    def __str__(self):
        return self.title

    @property
    def is_published(self):
        return self.status == self.Status.PUBLISHED

    @property
    def reading_time(self):
        return max(1, round(len(self.content.split()) / 200))

    def get_absolute_url(self):
        return reverse("blogs:post_detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title, 200)
        if not self.excerpt:
            self.excerpt = Truncator(strip_tags(self.content)).chars(200)
        # publication date follows the status
        if self.status == self.Status.PUBLISHED:
            if not self.published_at:
                self.published_at = timezone.now()
        else:
            self.published_at = None
        super().save(*args, **kwargs)
