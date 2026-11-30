from functools import cached_property
from django.contrib.auth.models import AbstractUser, Group as BaseGroup
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    ignored_positive_tags = models.TextField(
        blank=True,
        default="masterpiece, best quality, high quality, absurdres, newest, very aesthetic, very awa, amazing quality",
        verbose_name=_("Ignored positive tags"),
        help_text=_(
            "Comma-separated. These tags will be excluded from positive tag statistics."
        ),
    )
    ignored_negative_tags = models.TextField(
        blank=True,
        default="worst quality, low quality, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, jpeg artifacts, signature, watermark, username, blurry",
        verbose_name=_("Ignored negative tags"),
        help_text=_(
            "Comma-separated. These tags will be excluded from negative tag statistics."
        ),
    )

    @staticmethod
    def _parse_tags(raw_text: str | None) -> set[str]:
        if not raw_text:
            return set()
        return {tag.strip().lower() for tag in raw_text.split(",") if tag.strip()}

    @cached_property
    def ignored_positive_set(self) -> set[str]:
        return self._parse_tags(self.ignored_positive_tags)

    @cached_property
    def ignored_negative_set(self) -> set[str]:
        return self._parse_tags(self.ignored_negative_tags)


class Group(BaseGroup):
    class Meta:
        proxy = True
        verbose_name = _("Group")
        verbose_name_plural = _("Groups")
