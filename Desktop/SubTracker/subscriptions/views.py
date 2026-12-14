from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm, RegisterForm
from .models import Profile, Subscription


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            return redirect("profile")
    else:
        form = RegisterForm()

    return render(request, "subscriptions/register.html", {"form": form})


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)

    active_subscriptions_count = Subscription.objects.filter(
        user=request.user,
        is_active=True,
    ).count()

    return render(
        request,
        "subscriptions/profile.html",
        {
            "form": form,
            "active_subscriptions_count": active_subscriptions_count,
        },
    )
