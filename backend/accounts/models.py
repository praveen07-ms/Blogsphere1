from django.conf import settings
from django.core.validators import MaxLengthValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from .validators import validate_image_size


class UserProfile(models.Model):
    """Extra information attached to Django's built-in User."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(blank=True, validators=[MaxLengthValidator(500)])
    profile_image = models.ImageField(upload_to="profiles/", blank=True, null=True, validators=[validate_image_size])
    show_email = models.BooleanField(default=False, help_text="Show my email address on my public profile.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Profile of {self.user.username}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    """Every new user automatically receives a profile."""
    if created:
        UserProfile.objects.get_or_create(user=instance)
