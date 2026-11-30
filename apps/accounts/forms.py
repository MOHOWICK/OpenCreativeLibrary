from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class BootstrapFormMixin:
    """Автоматически добавляет классы Bootstrap 5 и подсветку ошибок всем полям формы."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            widget_type = field.widget.__class__.__name__

            if widget_type in ["CheckboxInput", "RadioSelect"]:
                css_class = "form-check-input"
            elif widget_type in ["Select", "SelectMultiple"]:
                css_class = "form-select"
            else:
                css_class = "form-control"

            if self.is_bound and field_name in self.errors:
                css_class += " is-invalid"

            existing_class = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{existing_class} {css_class}".strip()


class CustomUserLoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class CustomUserCreationForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)


class UserSettingsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["ignored_positive_tags", "ignored_negative_tags"]
        widgets = {
            "ignored_positive_tags": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace small",
                    "rows": 7,
                    "placeholder": "masterpiece, best quality, ...",
                }
            ),
            "ignored_negative_tags": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace small",
                    "rows": 5,
                    "placeholder": "worst quality, low quality, ...",
                }
            ),
        }
