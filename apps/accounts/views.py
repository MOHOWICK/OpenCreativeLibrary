import logging
from typing import Any
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpRequest, HttpResponse
from django.views.generic import CreateView, UpdateView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

from .models import User
from .forms import (
    CustomUserCreationForm as UserCreationForm,
    CustomUserLoginForm as AuthenticationForm,
    UserSettingsForm,
)

logger = logging.getLogger(__name__)


class LoginUserView(LoginView):
    form_class = AuthenticationForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs: Any):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Login")
        return context

    def form_valid(self, form):
        user = form.get_user()
        messages.success(
            self.request,
            _("Welcome back, %(username)s!") % {"username": user.get_username()},
        )
        return super().form_valid(form)


class RegisterUserView(CreateView):
    form_class = UserCreationForm
    template_name = "accounts/register.html"
    redirect_authenticated_user = True
    success_url = reverse_lazy("index")
    object: User

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        if request.user.is_authenticated:
            return redirect("index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs: Any):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Registration")
        return context

    def form_valid(self, form) -> HttpResponse:
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(
            self.request,
            _("Account created successfully! Welcome to OpenCreativeLibrary."),
        )
        return response


class LogoutUserView(LogoutView):
    def post(self, request, *args, **kwargs):
        messages.info(request, _("You have been signed out. See you soon!"))
        return super().post(request, *args, **kwargs)


class UserSettingsUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserSettingsForm
    template_name = "accounts/settings.html"
    success_url = reverse_lazy("accounts:settings")

    def get_object(self, queryset=None):
        return self.request.user

    def get_context_data(self, **kwargs: Any):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Settings")
        return context

    def form_valid(self, form):
        messages.success(self.request, _("Settings saved"))
        return super().form_valid(form)
