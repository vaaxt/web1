from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProfileForm, RegisterForm, SubscriptionForm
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


@login_required
def subscription_list(request):
    subscriptions = Subscription.objects.filter(user=request.user).order_by(
        "next_payment"
    )

    category = request.GET.get("category")
    if category:
        subscriptions = subscriptions.filter(category=category)

    search = request.GET.get("search")
    if search:
        subscriptions = subscriptions.filter(name__icontains=search)

    total_monthly_cost = 0
    for subscription in subscriptions:
        if subscription.is_active:
            if subscription.period == "Monthly":
                total_monthly_cost += subscription.price
            elif subscription.period == "Yearly":
                total_monthly_cost += subscription.price // 12

    return render(
        request,
        "subscriptions/subscription_list.html",
        {
            "subscriptions": subscriptions,
            "total_monthly_cost": total_monthly_cost,
            "selected_category": category or "",
            "category_choices": Subscription.CATEGORY_CHOICES,
            "search": search or "",
        },
    )


@login_required
def subscription_create(request):
    if request.method == "POST":
        form = SubscriptionForm(request.POST)
        if form.is_valid():
            subscription = form.save(commit=False)
            subscription.user = request.user
            subscription.save()
            return redirect("subscription_list")
    else:
        form = SubscriptionForm()

    return render(
        request,
        "subscriptions/subscription_form.html",
        {"form": form, "title": "Add subscription"},
    )


@login_required
def subscription_update(request, pk):
    subscription = get_object_or_404(Subscription, pk=pk, user=request.user)

    if request.method == "POST":
        form = SubscriptionForm(request.POST, instance=subscription)
        if form.is_valid():
            form.save()
            return redirect("subscription_list")
    else:
        form = SubscriptionForm(instance=subscription)

    return render(
        request,
        "subscriptions/subscription_form.html",
        {"form": form, "title": "Edit subscription"},
    )


@login_required
def subscription_delete(request, pk):
    subscription = get_object_or_404(Subscription, pk=pk, user=request.user)

    if request.method == "POST":
        subscription.delete()
        return redirect("subscription_list")

    return render(
        request,
        "subscriptions/subscription_confirm_delete.html",
        {"subscription": subscription},
    )
