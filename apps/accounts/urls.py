from django.urls import path
from . import views

app_name = "accounts"
urlpatterns = [
    path("login/", views.LoginUserView.as_view(), name="login"),
    path("logout/", views.LogoutUserView.as_view(), name="logout"),
    path("register/", views.RegisterUserView.as_view(), name="register"),
    path("settings/", views.UserSettingsUpdateView.as_view(), name="settings"),
]
