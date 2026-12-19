from django import forms

from .models import Settings


class SettingsForm(forms.ModelForm):
    class Meta:
        model = Settings
        fields = "__all__"
        widgets = {
            "ignored_positive_tags": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace rounded-3",
                    "rows": 7,
                    "spellcheck": "false",
                    "placeholder": "masterpiece, best quality, ...",
                }
            ),
            "ignored_negative_tags": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace rounded-3",
                    "rows": 5,
                    "spellcheck": "false",
                    "placeholder": "worst quality, low quality, ...",
                }
            ),
            "mature_tags": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace rounded-3",
                    "rows": 7,
                    "spellcheck": "false",
                    "placeholder": "nsfw, nude, explicit, ...",
                }
            ),
            "show_mature": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
            "convert_to_jpg": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
        }
