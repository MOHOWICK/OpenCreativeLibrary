from django import forms
from django.core.validators import FileExtensionValidator


class BatchUploadForm(forms.Form):
    file = forms.ImageField(
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg"],
                message="Поддерживаются только изображения в форматах PNG и JPEG.",
            )
        ]
    )
