from pathlib import Path

from django.db import models
from django.core.validators import FileExtensionValidator
from django.urls import reverse


class Artwork(models.Model):
    hash = models.CharField(
        max_length=26,
        unique=True,
        verbose_name="Hash (ULID)",
    )

    original_file = models.ImageField(
        upload_to="originals/",
        max_length=255,
        verbose_name="Original (JPG)",
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg"],
                message="Only PNG and JPEG images are allowed.",
            )
        ],
    )
    thumbnail_file = models.ImageField(
        upload_to="thumbs/",
        max_length=255,
        blank=True,
        verbose_name="Thumbnail (WebP)",
    )

    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Модель",
    )
    positive_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name="Positive промпт",
    )
    negative_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name="Negative промпт",
    )
    seed = models.PositiveBigIntegerField(
        blank=True,
        null=True,
        verbose_name="Seed",
    )
    steps = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Steps",
    )
    cfg_scale = models.FloatField(
        blank=True,
        null=True,
        verbose_name="CFG Scale",
    )
    is_mature = models.BooleanField(
        default=False,
        verbose_name="Mature Content",
    )
    is_hidden = models.BooleanField(
        default=False,
        verbose_name="Hidden Content",
        db_index=True,
    )

    width = models.PositiveIntegerField(
        blank=True,
        null=True,
        editable=False,
        verbose_name="Width",
    )
    height = models.PositiveIntegerField(
        blank=True,
        null=True,
        editable=False,
        verbose_name="Height",
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name="Uploaded at",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Updated at",
    )

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Artwork"
        verbose_name_plural = "Artworks"

    def __str__(self) -> str:
        return f"Artwork {self.hash[:10]}"

    def get_absolute_url(self):
        return reverse("library:artwork_detail", kwargs={"hash": self.hash})

    @property
    def file_extension(self) -> str:
        if not self.original_file:
            return ".jpg"
        return Path(self.original_file.name).suffix.lower() or ".jpg"

    def save(self, *args, **kwargs):
        if self.hash:
            sharded_path = f"{self.hash[0:2]}/{self.hash[2:4]}/{self.hash[4:6]}/"
            if self.original_file and sharded_path not in self.original_file.name:
                ext = Path(self.original_file.name).suffix.lower() or ".jpg"
                self.original_file.name = f"{sharded_path}{self.hash}{ext}"
            if self.thumbnail_file and sharded_path not in self.thumbnail_file.name:
                self.thumbnail_file.name = f"{sharded_path}{self.hash}.webp"
        super().save(*args, **kwargs)
