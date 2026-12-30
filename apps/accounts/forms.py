from django import forms
from django.contrib.auth import get_user_model, forms as auth_forms

User = get_user_model()


class CustomAuthenticationForm(auth_forms.AuthenticationForm):
    username = forms.CharField(
        label="Имя пользователя",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Логин",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "••••••••",
                "autocomplete": "current-password",
                ":type": "show_password ? 'text' : 'password'",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Автоматически добавляем класс is-invalid при ошибке валидации
        for field_name, field in self.fields.items():
            if self.errors.get(field_name):
                existing_classes = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"{existing_classes} is-invalid".strip()


class CustomUserCreationForm(auth_forms.UserCreationForm):
    class Meta(auth_forms.UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        placeholders = {
            "username": "Придумайте логин",
            "email": "Email (необязательно)",
            "password1": "••••••••",
            "password2": "••••••••",
        }
        autocompletes = {
            "username": "username",
            "email": "email",
            "password1": "new-password",
            "password2": "new-password",
        }

        for field_name, field in self.fields.items():
            css_class = "form-control"
            if self.errors.get(field_name):
                css_class += " is-invalid"

            field.widget.attrs.update(
                {
                    "class": css_class,
                    "placeholder": placeholders.get(field_name, ""),
                    "autocomplete": autocompletes.get(field_name, "off"),
                }
            )

        # Добавляем Alpine-реактивность для обоих полей пароля
        self.fields["password1"].widget.attrs[
            ":type"
        ] = "show_password1 ? 'text' : 'password'"
        self.fields["password2"].widget.attrs[
            ":type"
        ] = "show_password2 ? 'text' : 'password'"
        self.fields["username"].widget.attrs["autofocus"] = True


class UserSettingsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "first_name",
            "email",
            "mature_filter_mode",
            "items_per_page",
        )
        help_texts = {
            "first_name": (
                "Необязательно. Будет отображаться вместо логина, если заполнено."
            ),
            "email": (
                "Необязательно. В локальной версии не используется — оставлено для совместимости и возможных уведомлений."
            ),
        }
        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Отображаемое имя",
                    "aria-describedby": "first_nameHelp",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "user@example.com",
                    "aria-describedby": "emailHelp",
                }
            ),
            "mature_filter_mode": forms.Select(
                attrs={
                    "class": "form-select",
                    "aria-describedby": "mature_filter_modeHelp",
                }
            ),
            "items_per_page": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 10,
                    "max": 200,
                    "step": 1,
                    "aria-describedby": "items_per_pageHelp",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if self.errors.get(field_name):
                existing = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"{existing} is-invalid".strip()
