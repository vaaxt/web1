from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import (
    profile_view,
    register_view,
    subscription_create,
    subscription_delete,
    subscription_list,
    subscription_update,
)

urlpatterns = [
    path("", subscription_list, name="subscription_list"),
    path("create/", subscription_create, name="subscription_create"),
    path("update/<int:pk>/", subscription_update, name="subscription_update"),
    path("delete/<int:pk>/", subscription_delete, name="subscription_delete"),
    path("register/", register_view, name="register"),
    path(
        "login/",
        LoginView.as_view(template_name="subscriptions/login.html"),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("profile/", profile_view, name="profile"),
]
