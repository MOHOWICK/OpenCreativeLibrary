from django import forms
from django.core.validators import FileExtensionValidator

from .models import Artwork, Gallery, Note


class BatchUploadForm(forms.Form):
    file = forms.ImageField(
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg"],
                message="Поддерживаются только изображения в форматах PNG и JPEG.",
            )
        ]
    )


class ArtworkUpdateForm(forms.ModelForm):
    galleries = forms.ModelMultipleChoiceField(
        queryset=Gallery.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={"class": "form-check-input mt-0"}),
        required=False,
        label="Галереи",
    )

    class Meta:
        model = Artwork
        fields = (
            "model_name",
            "positive_prompt",
            "negative_prompt",
            "seed",
            "steps",
            "cfg_scale",
            "is_mature",
            "is_hidden",
        )
        widgets = {
            "model_name": forms.TextInput(
                attrs={
                    "class": "form-control form-control-sm",
                    "list": "models-datalist",
                }
            ),
            "positive_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace",
                    "rows": 7,
                    "spellcheck": "false",
                }
            ),
            "negative_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace",
                    "rows": 5,
                    "spellcheck": "false",
                }
            ),
            "seed": forms.NumberInput(
                attrs={"class": "form-control form-control-sm font-monospace"}
            ),
            "steps": forms.NumberInput(
                attrs={"class": "form-control form-control-sm font-monospace"}
            ),
            "cfg_scale": forms.NumberInput(
                attrs={
                    "class": "form-control form-control-sm font-monospace",
                    "step": "0.1",
                }
            ),
            "is_mature": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
            "is_hidden": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["galleries"].initial = self.instance.galleries.all()

        self.available_models = (
            Artwork.objects.exclude(model_name__isnull=True)
            .exclude(model_name__exact="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )

    def save(self, commit: bool = True) -> Artwork:
        artwork = super().save(commit=commit)
        if commit:
            artwork.galleries.set(self.cleaned_data["galleries"])
        return artwork


class GalleryForm(forms.ModelForm):
    class Meta:
        model = Gallery
        fields = ("name", "description", "color", "style", "hidden_cover")
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control form-control-sm rounded-3"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control form-control-sm rounded-3", "rows": 5}
            ),
            "color": forms.Select(
                attrs={
                    "class": "form-select form-select-sm rounded-3",
                    "id": "id_gallery_color",
                }
            ),
            "style": forms.Select(
                attrs={
                    "class": "form-select form-select-sm rounded-3",
                    "id": "id_gallery_style",
                }
            ),
            "hidden_cover": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if self.user:
            qs = Gallery.objects.filter(user=self.user, name__iexact=name)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("Галерея с таким названием уже существует.")
        return name


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = [
            "title",
            "category",
            "is_pinned",
            "is_hidden",
            "content",
            "model_name",
            "positive_prompt",
            "negative_prompt",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control form-control-sm rounded-3"}
            ),
            "category": forms.Select(
                attrs={
                    "class": "form-select form-select-sm rounded-3",
                    "x-model": "category",
                }
            ),
            "is_pinned": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
            "is_hidden": forms.CheckboxInput(
                attrs={"class": "form-check-input", "role": "switch"}
            ),
            "content": forms.Textarea(
                attrs={"class": "form-control form-control-sm rounded-3", "rows": 8}
            ),
            "model_name": forms.TextInput(
                attrs={
                    "class": "form-control form-control-sm rounded-3",
                    "list": "model-names-list",
                }
            ),
            "positive_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace rounded-3",
                    "rows": 7,
                    "x-ref": "positive",
                }
            ),
            "negative_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace rounded-3",
                    "rows": 5,
                    "x-ref": "negative",
                }
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
