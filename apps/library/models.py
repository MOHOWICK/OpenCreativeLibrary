from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class Artwork(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="artworks",
        verbose_name=_("User"),
    )
    hash = models.CharField(
        max_length=26,
        unique=True,
        verbose_name=_("Hash (ULID)"),
    )

    original_file = models.ImageField(
        upload_to="originals/",
        max_length=255,
        verbose_name=_("Original (JPG)"),
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg"],
                message=_("Only PNG and JPEG images are allowed."),
            )
        ],
    )
    thumbnail_file = models.ImageField(
        upload_to="thumbs/",
        max_length=255,
        blank=True,
        verbose_name=_("Thumbnail (WebP)"),
    )

    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name=_("Model"),
    )
    positive_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Positive Prompt"),
    )
    negative_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Negative Prompt"),
    )
    seed = models.PositiveBigIntegerField(
        blank=True,
        null=True,
        verbose_name=_("Seed"),
    )
    steps = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name=_("Steps"),
    )
    cfg_scale = models.FloatField(
        blank=True,
        null=True,
        verbose_name=_("CFG Scale"),
    )

    width = models.PositiveIntegerField(
        blank=True,
        null=True,
        editable=False,
        verbose_name=_("Width"),
    )
    height = models.PositiveIntegerField(
        blank=True,
        null=True,
        editable=False,
        verbose_name=_("Height"),
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Uploaded at"),
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated at"),
    )

    class Meta:
        indexes = [
            models.Index(fields=["user", "-uploaded_at"], name="artwork_user_date_idx"),
            models.Index(fields=["user", "model_name"], name="artwork_user_model_idx"),
        ]
        ordering = ["-uploaded_at"]
        verbose_name = _("Artwork")
        verbose_name_plural = _("Artworks")

    def __str__(self) -> str:
        return f"Artwork {self.hash[:10]} ({self.user})"

    def get_absolute_url(self):
        return reverse("library:artwork_detail", kwargs={"hash": self.hash})

    def save(self, *args, **kwargs):
        if self.hash and self.original_file and self.thumbnail_file:
            sharded_path = f"{self.hash[0:2]}/{self.hash[2:4]}/{self.hash[4:6]}/"
            if sharded_path not in self.original_file.name:
                self.original_file.name = f"{sharded_path}{self.hash}.jpg"
            if sharded_path not in self.thumbnail_file.name:
                self.thumbnail_file.name = f"{sharded_path}{self.hash}.webp"
        super().save(*args, **kwargs)


class Gallery(models.Model):
    class BadgeColor(models.TextChoices):
        PRIMARY = "primary", _("Blue")
        SECONDARY = "secondary", _("Gray")
        SUCCESS = "success", _("Green")
        DANGER = "danger", _("Red")
        WARNING = "warning", _("Yellow")
        INFO = "info", _("Cyan")
        LIGHT = "light", _("Light")
        DARK = "dark", _("Dark")

    class BadgeStyle(models.TextChoices):
        SOLID = "solid", _("Solid")
        SUBTLE = "subtle", _("Subtle")
        SUBTLE_BORDER = "subtle_border", _("Subtle with border")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="galleries",
        verbose_name=_("User"),
    )
    name = models.CharField(
        max_length=120,
        verbose_name=_("Name"),
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("Description"),
    )
    color = models.CharField(
        max_length=20,
        choices=BadgeColor.choices,
        default=BadgeColor.SECONDARY,
        verbose_name=_("Color"),
    )
    style = models.CharField(
        max_length=20,
        choices=BadgeStyle.choices,
        default=BadgeStyle.SUBTLE_BORDER,
        verbose_name=_("Badge style"),
    )
    artworks = models.ManyToManyField(
        Artwork,
        blank=True,
        related_name="galleries",
        verbose_name=_("Artworks"),
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Created at"),
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("Updated at"),
    )
    hidden_cover = models.BooleanField(
        default=False,
        verbose_name=_("Hide cover"),
    )

    class Meta:
        verbose_name = _("Gallery")
        verbose_name_plural = _("Galleries")
        ordering = ["name"]
        indexes = [
            models.Index(fields=["user", "name"], name="gallery_user_name_idx"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "name"],
                name="unique_user_gallery_name",
            )
        ]

    def __str__(self):
        return self.name

    @property
    def badge_css_class(self) -> str:
        """Готовые CSS-классы Bootstrap 5.3 для бейджа галереи."""
        if self.style == self.BadgeStyle.SOLID:
            return f"text-bg-{self.color}"
        if self.style == self.BadgeStyle.SUBTLE:
            return f"bg-{self.color}-subtle text-{self.color}-emphasis"
        return f"bg-{self.color}-subtle text-{self.color}-emphasis border border-{self.color}-subtle"


class Note(models.Model):
    class Category(models.TextChoices):
        PROMPT = "prompt", _("Prompt & Syntax")
        SETTINGS = "settings", _("Settings & Params")
        MODEL = "model", _("Model / LoRA")
        LIFEHACK = "lifehack", _("Lifehack / Workflow")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notes",
        verbose_name=_("User"),
    )
    title = models.CharField(
        max_length=150,
        verbose_name=_("Title"),
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.LIFEHACK,
        db_index=True,
        verbose_name=_("Category"),
    )
    content = models.TextField(
        verbose_name=_("Content"),
    )
    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        db_index=True,
        verbose_name=_("Model"),
    )
    positive_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Positive Prompt"),
    )
    negative_prompt = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("Negative Prompt"),
    )
    is_pinned = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name=_("Pinned"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["user", "-is_pinned", "-updated_at"],
                name="note_user_pinned_date_idx",
            ),
        ]
        ordering = ["-is_pinned", "-updated_at"]
        verbose_name = _("Note")
        verbose_name_plural = _("Notes")

    def __str__(self) -> str:
        return self.title
