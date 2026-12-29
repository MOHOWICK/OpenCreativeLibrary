from django.contrib.auth import views as auth_views
from django.urls import path

from .views import LoginView, RegisterView, UserSettingsView

app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),
    path("register/", RegisterView.as_view(), name="register"),
    path("settings/", UserSettingsView.as_view(), name="settings"),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
]
