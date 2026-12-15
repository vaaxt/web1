from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile, Subscription


class AuthenticationAndProfileTests(TestCase):
    def test_registration_creates_profile_and_logs_user_in(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertRedirects(response, reverse("profile"))
        user = User.objects.get(username="newuser")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))

    def test_profile_requires_login_and_can_be_updated(self):
        user = User.objects.create_user(username="existinguser", password="test-pass-123")
        profile = Profile.objects.create(user=user)
        Subscription.objects.create(
            user=user,
            name="Active service",
            price=100,
            next_payment=date(2027, 1, 1),
        )
        Subscription.objects.create(
            user=user,
            name="Inactive service",
            price=100,
            next_payment=date(2027, 1, 1),
            is_active=False,
        )

        response = self.client.get(reverse("profile"))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('profile')}",
        )

        self.client.force_login(user)
        response = self.client.get(reverse("profile"))
        self.assertContains(response, "Active subscriptions: 1")

        response = self.client.post(reverse("profile"), {"currency": "USD"})
        self.assertRedirects(response, reverse("profile"))
        profile.refresh_from_db()
        self.assertEqual(profile.currency, "USD")


class SubscriptionCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="test-pass-123")
        self.other_user = User.objects.create_user(
            username="someone-else",
            password="test-pass-123",
        )

    def test_subscription_views_require_login(self):
        urls = [
            reverse("subscription_list"),
            reverse("subscription_create"),
            reverse("subscription_update", args=[1]),
            reverse("subscription_delete", args=[1]),
        ]

        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.url.startswith(reverse("login")))

    def test_create_update_delete_and_owner_access(self):
        self.client.force_login(self.user)
        subscription_data = {
            "name": "Music service",
            "category": "Music",
            "price": "1200",
            "period": "Yearly",
            "next_payment": "2027-01-15",
            "is_active": "on",
        }

        response = self.client.post(
            reverse("subscription_create"),
            subscription_data,
        )
        self.assertRedirects(response, reverse("subscription_list"))
        subscription = Subscription.objects.get(name="Music service")
        self.assertEqual(subscription.user, self.user)

        response = self.client.post(
            reverse("subscription_update", args=[subscription.pk]),
            {**subscription_data, "name": "Updated music service"},
        )
        self.assertRedirects(response, reverse("subscription_list"))
        subscription.refresh_from_db()
        self.assertEqual(subscription.name, "Updated music service")

        other_subscription = Subscription.objects.create(
            user=self.other_user,
            name="Private service",
            price=500,
            next_payment=date(2027, 1, 1),
        )
        self.assertEqual(
            self.client.get(
                reverse("subscription_update", args=[other_subscription.pk])
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("subscription_delete", args=[other_subscription.pk])
            ).status_code,
            404,
        )
        self.assertTrue(
            Subscription.objects.filter(pk=other_subscription.pk).exists()
        )

        response = self.client.post(
            reverse("subscription_delete", args=[subscription.pk])
        )
        self.assertRedirects(response, reverse("subscription_list"))
        self.assertFalse(Subscription.objects.filter(pk=subscription.pk).exists())

    def test_list_filters_own_subscriptions_and_calculates_monthly_cost(self):
        self.client.force_login(self.user)
        Subscription.objects.create(
            user=self.user,
            name="Monthly music",
            category="Music",
            price=150,
            period="Monthly",
            next_payment=date(2027, 2, 1),
        )
        Subscription.objects.create(
            user=self.user,
            name="Yearly games",
            category="Games",
            price=1201,
            period="Yearly",
            next_payment=date(2027, 1, 1),
        )
        Subscription.objects.create(
            user=self.user,
            name="Inactive movies",
            category="Movies",
            price=300,
            is_active=False,
            next_payment=date(2027, 3, 1),
        )
        Subscription.objects.create(
            user=self.other_user,
            name="Other user's subscription",
            category="Music",
            price=999,
            next_payment=date(2027, 1, 1),
        )

        response = self.client.get(reverse("subscription_list"))
        self.assertContains(response, "Monthly total: 250")
        self.assertContains(response, "Yearly games")
        self.assertNotContains(response, "Other user's subscription")
        self.assertEqual(
            [item.name for item in response.context["subscriptions"]],
            ["Yearly games", "Monthly music", "Inactive movies"],
        )

        response = self.client.get(
            reverse("subscription_list"),
            {"category": "Music", "search": "monthly"},
        )
        self.assertEqual(
            [item.name for item in response.context["subscriptions"]],
            ["Monthly music"],
        )
