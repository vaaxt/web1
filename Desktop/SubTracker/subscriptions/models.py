from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    currency = models.CharField(max_length=10, default="KGS")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    def __str__(self):
        return self.user.username


class Subscription(models.Model):
    CATEGORY_CHOICES = [
        ("Music", "Music"),
        ("Movies", "Movies"),
        ("Work", "Work"),
        ("Games", "Games"),
        ("Other", "Other"),
    ]

    PERIOD_CHOICES = [
        ("Monthly", "Monthly"),
        ("Yearly", "Yearly"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="Other",
    )
    price = models.IntegerField()
    period = models.CharField(
        max_length=20,
        choices=PERIOD_CHOICES,
        default="Monthly",
    )
    next_payment = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
