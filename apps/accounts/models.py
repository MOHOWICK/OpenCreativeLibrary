from django.contrib.auth.models import AbstractUser, Group as BaseGroup
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class User(AbstractUser):
    class MatureFilterMode(models.TextChoices):
        HIDE = "hide", "Скрывать полностью"
        BLUR = "blur", "Скрывать под блюром"
        SHOW = "show", "Показывать всегда"

    mature_filter_mode = models.CharField(
        max_length=10,
        choices=MatureFilterMode.choices,
        default=MatureFilterMode.BLUR,
        verbose_name="Фильтр mature-контента (18+)",
        help_text="Определяет, как отображаются NSFW/18+ арты в галереях и поиске.",
    )

    items_per_page = models.PositiveSmallIntegerField(
        default=50,
        validators=[MinValueValidator(10), MaxValueValidator(200)],
        verbose_name="Количество артов на странице",
        help_text=(
            "От 10 до 200. Сколько карточек подгружать за один раз при прокрутке."
        ),
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class Group(BaseGroup):
    class Meta:
        proxy = True
        verbose_name = "Группа"
        verbose_name_plural = "Группы"
