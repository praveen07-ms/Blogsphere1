from django import template
from django.core.exceptions import ObjectDoesNotExist

register = template.Library()


@register.inclusion_tag("partials/_avatar.html")
def avatar(user, size=40):
    """Render a user's profile picture, or a coloured initial when there is none."""
    image_url = None
    try:
        if user.profile.profile_image:
            image_url = user.profile.profile_image.url
    except (ObjectDoesNotExist, ValueError):
        pass
    name = user.get_full_name() or user.get_username()
    return {
        "image_url": image_url,
        "name": name,
        "initial": name[:1].upper(),
        "size": size,
        "font": int(int(size) * 0.42),
    }


@register.filter
def display_name(user):
    return user.get_full_name() or user.get_username()
