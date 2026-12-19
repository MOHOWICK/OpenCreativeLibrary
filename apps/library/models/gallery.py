from django.db import models

from .artwork import Artwork


class Gallery(models.Model):
    class BadgeColor(models.TextChoices):
        PRIMARY = "primary", "Синий"
        SECONDARY = "secondary", "Серый"
        SUCCESS = "success", "Зелёный"
        DANGER = "danger", "Красный"
        WARNING = "warning", "Жёлтый"
        INFO = "info", "Голубой"
        LIGHT = "light", "Светлый"
        DARK = "dark", "Тёмный"

    class BadgeStyle(models.TextChoices):
        SOLID = "solid", "Сплошной"
        SUBTLE = "subtle", "Мягкий фон"
        SUBTLE_BORDER = "subtle_border", "Мягкий фон с рамкой"

    name = models.CharField(
        max_length=120,
        verbose_name="Название",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )
    color = models.CharField(
        max_length=20,
        choices=BadgeColor.choices,
        default=BadgeColor.SECONDARY,
        verbose_name="Цвет",
    )
    style = models.CharField(
        max_length=20,
        choices=BadgeStyle.choices,
        default=BadgeStyle.SUBTLE_BORDER,
        verbose_name="Стиль бейджа",
    )
    artworks = models.ManyToManyField(
        Artwork,
        blank=True,
        related_name="galleries",
        verbose_name="Арты",
    )
    cover = models.ForeignKey(
        Artwork,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="covered_galleries",
        verbose_name="Арт для обложки",
    )
    hidden_cover = models.BooleanField(
        default=False,
        verbose_name="Скрывать обложку",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Галерея"
        verbose_name_plural = "Галереи"
        ordering = ["name"]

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
