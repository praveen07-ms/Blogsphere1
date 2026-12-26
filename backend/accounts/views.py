from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from blogs.models import Post

from .forms import LoginForm, ProfileForm, RegisterForm, UserUpdateForm
from .models import UserProfile

User = get_user_model()


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to BlogSphere, {user.username}! Your account has been created.")
        return redirect("dashboard:dashboard")
    return render(request, "accounts/register.html", {"form": form})


class BlogSphereLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Welcome back, {form.get_user().username}!")
        return response


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("blogs:home")


def profile_detail(request, username):
    owner = get_object_or_404(User.objects.select_related("profile"), username=username, is_active=True)
    profile, _ = UserProfile.objects.get_or_create(user=owner)
    posts = (
        Post.objects.filter(author=owner, status=Post.Status.PUBLISHED)
        .select_related("category", "author__profile")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-published_at")
    )
    page_obj = Paginator(posts, 6).get_page(request.GET.get("page"))
    can_see_email = bool(owner.email) and (profile.show_email or request.user == owner)
    return render(
        request,
        "accounts/profile.html",
        {"owner": owner, "profile": profile, "page_obj": page_obj, "can_see_email": can_see_email},
    )


@login_required
def profile_edit(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    user_form = UserUpdateForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST":
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile_edit")
        messages.error(request, "Please correct the errors below.")
    return render(request, "accounts/profile_edit.html", {"user_form": user_form, "profile_form": profile_form, "profile": profile})
