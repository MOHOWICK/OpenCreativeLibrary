from django.db import models


class Note(models.Model):
    class Category(models.TextChoices):
        PROMPT = "prompt", "Промпты и синтаксис"
        SETTINGS = "settings", "Настройки и параметры"
        MODEL = "model", "Модель / LoRA"
        LIFEHACK = "lifehack", "Лайфхак / Воркфлоу"
        MIX = "mix", "Микс промптов"

    title = models.CharField(
        max_length=150,
        verbose_name="Заголовок",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.LIFEHACK,
        db_index=True,
        verbose_name="Категория",
    )
    content = models.TextField(
        verbose_name="Текст заметки",
    )
    model_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        db_index=True,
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
    is_pinned = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Закреплено",
    )
    is_hidden = models.BooleanField(
        default=False,
        db_index=True,
        verbose_name="Скрыто из списка",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["-is_pinned", "-updated_at"],
                name="note_pinned_date_idx",
            ),
        ]
        ordering = ["-is_pinned", "-updated_at"]
        verbose_name = "Note"
        verbose_name_plural = "Notes"

    def __str__(self) -> str:
        return self.title
