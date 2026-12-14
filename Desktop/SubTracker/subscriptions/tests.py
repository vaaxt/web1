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
