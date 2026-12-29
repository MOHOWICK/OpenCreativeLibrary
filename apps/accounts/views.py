from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as BaseLoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from .forms import CustomAuthenticationForm, CustomUserCreationForm, UserSettingsForm


class LoginView(BaseLoginView):
    template_name = "accounts/login.html"
    authentication_form = CustomAuthenticationForm
    redirect_authenticated_user = True


class RegisterView(CreateView):
    template_name = "accounts/register.html"
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("core:index")

    def dispatch(self, request, *args, **kwargs):
        # Если пользователь уже вошел в аккаунт — перекидываем на главную
        if request.user.is_authenticated:
            return redirect("core:index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        # Сразу авторизуем нового пользователя после создания аккаунта
        login(self.request, self.object)
        messages.success(self.request, f"Добро пожаловать, {self.object.username}!")
        return response


class UserSettingsView(LoginRequiredMixin, UpdateView):
    template_name = "accounts/settings.html"
    form_class = UserSettingsForm
    success_url = reverse_lazy("accounts:settings")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Настройки профиля успешно сохранены.")
        return super().form_valid(form)
