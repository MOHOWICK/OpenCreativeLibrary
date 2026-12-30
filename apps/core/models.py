from django.core.cache import cache
from django.db import models

DEFAULT_IGNORED_POSITIVE = "masterpiece, best quality, high quality, absurdres, newest, very aesthetic, very awa, amazing quality"
DEFAULT_IGNORED_NEGATIVE = "worst quality, low quality, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, jpeg artifacts, signature, watermark, username, blurry"
DEFAULT_MATURE_TAGS = "nsfw, nude, naked, nipples, areola, pussy, vagina, penis, cock, dick, cum, semen, ejaculation, sex, intercourse, blowjob, handjob, footjob, titfuck, paizuri, anal, dildo, vibrator, masturbation, fingering, hentai, explicit, uncensored, topless, bottomless, erotic, porn, cumshot, creampie, gangbang, threesome, bdsm, bondage, guro, gore, blood"


class Settings(models.Model):
    ignored_positive_tags = models.TextField(
        blank=True,
        default=DEFAULT_IGNORED_POSITIVE,
        verbose_name="Игнорируемые положительные теги",
        help_text="Через запятую. Эти теги не учитываются в статистике положительных промптов.",
    )
    ignored_negative_tags = models.TextField(
        blank=True,
        default=DEFAULT_IGNORED_NEGATIVE,
        verbose_name="Игнорируемые отрицательные теги",
        help_text="Через запятую. Эти теги не учитываются в статистике отрицательных промптов.",
    )
    mature_tags = models.TextField(
        blank=True,
        default=DEFAULT_MATURE_TAGS,
        verbose_name="Mature / NSFW теги",
        help_text="Через запятую. Если хотя бы один из этих тегов есть в positive-промпте, арт помечается как mature.",
    )
    convert_to_jpg = models.BooleanField(
        default=True,
        verbose_name="Конвертировать оригиналы в JPG",
        help_text="Если включено, загруженные оригиналы конвертируются в JPG для экономии места.",
    )

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return "Глобальные настройки проекта"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete("site_settings")

    def delete(self, *args, **kwargs):
        pass

    @staticmethod
    def _parse_tags(raw_tags: str) -> set[str]:
        if not raw_tags:
            return set()
        return {tag.strip().lower() for tag in raw_tags.split(",") if tag.strip()}

    @property
    def ignored_positive_tags_set(self) -> set[str]:
        return self._parse_tags(self.ignored_positive_tags)

    @property
    def ignored_negative_tags_set(self) -> set[str]:
        return self._parse_tags(self.ignored_negative_tags)

    @property
    def mature_tags_set(self) -> set[str]:
        return self._parse_tags(self.mature_tags)

    @classmethod
    def load(cls):
        """Удобный метод получения настроек с кэшированием."""
        obj = cache.get("site_settings")
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
            cache.set("site_settings", obj, timeout=3600)
        return obj
