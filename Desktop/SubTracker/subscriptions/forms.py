from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile, Subscription


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username"]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["currency", "avatar"]


class SubscriptionForm(forms.ModelForm):
    class Meta:
        model = Subscription
        exclude = ["user"]
        widgets = {
            "next_payment": forms.DateInput(attrs={"type": "date"}),
        }
