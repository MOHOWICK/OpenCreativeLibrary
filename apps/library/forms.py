from django import forms
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _

from .models import Artwork, Gallery, Note


class BatchUploadForm(forms.Form):
    file = forms.ImageField(
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg"],
                message=_("Only PNG and JPEG images are allowed."),
            )
        ]
    )


class ArtworkUpdateForm(forms.ModelForm):
    galleries = forms.ModelMultipleChoiceField(
        queryset=Gallery.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label=_("Galleries"),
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
        )
        widgets = {
            "model_name": forms.TextInput(attrs={"class": "form-control"}),
            "positive_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace small",
                    "rows": 7,
                }
            ),
            "negative_prompt": forms.Textarea(
                attrs={
                    "class": "form-control form-control-sm font-monospace small",
                    "rows": 5,
                }
            ),
            "seed": forms.NumberInput(attrs={"class": "form-control font-monospace"}),
            "steps": forms.NumberInput(attrs={"class": "form-control font-monospace"}),
            "cfg_scale": forms.NumberInput(
                attrs={"class": "form-control font-monospace", "step": "0.1"}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        galleries_field = self.fields.get("galleries")
        if (
            isinstance(galleries_field, forms.ModelMultipleChoiceField)
            and user is not None
        ):
            galleries_field.queryset = Gallery.objects.filter(user=user).order_by(
                "name"
            )
            if self.instance and self.instance.pk:
                self.initial["galleries"] = Gallery.objects.filter(
                    artworks=self.instance, user=user
                ).values_list("pk", flat=True)

    def save(self, commit=True):
        artwork = super().save(commit=commit)
        if commit and "galleries" in self.cleaned_data:
            selected_galleries = self.cleaned_data["galleries"]
            other_galleries = Gallery.objects.filter(artworks=artwork).exclude(
                user=artwork.user
            )
            artwork.galleries.set(list(selected_galleries) + list(other_galleries))  # type: ignore
        return artwork


class GalleryForm(forms.ModelForm):
    class Meta:
        model = Gallery
        fields = ("name", "description", "color", "style", "hidden_cover")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "color": forms.Select(
                attrs={"class": "form-select", "id": "id_gallery_color"}
            ),
            "style": forms.Select(
                attrs={"class": "form-select", "id": "id_gallery_style"}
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
                raise forms.ValidationError(
                    _("You already have a gallery with this name.")
                )
        return name


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = [
            "title",
            "category",
            "is_pinned",
            "content",
            "model_name",
            "positive_prompt",
            "negative_prompt",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "is_pinned": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "model_name": forms.TextInput(
                attrs={"class": "form-control", "list": "model-names-list"}
            ),
            "positive_prompt": forms.Textarea(
                attrs={"class": "form-control", "rows": 7}
            ),
            "negative_prompt": forms.Textarea(
                attrs={"class": "form-control", "rows": 5}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
