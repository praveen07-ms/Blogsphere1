from django.conf import settings
from django.core.validators import MaxLengthValidator
from django.db import models


class Comment(models.Model):
    post = models.ForeignKey("blogs.Post", on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    # Optional enhancement: one level of replies.
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies")
    content = models.TextField(validators=[MaxLengthValidator(2000)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["post", "created_at"], name="comment_post_created_idx")]

    def __str__(self):
        return f"{self.author} on “{self.post}”: {self.content[:40]}"

    @property
    def is_edited(self):
        return (self.updated_at - self.created_at).total_seconds() > 1
