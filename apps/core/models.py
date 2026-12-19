from django.db import models


class Settings(models.Model):
    ignored_positive_tags = models.TextField(
        blank=True,
        default="masterpiece, best quality, high quality, absurdres, newest, very aesthetic, very awa, amazing quality",
        verbose_name="Игнорируемые положительные теги",
        help_text="Через запятую. Эти теги не учитываются в статистике положительных промптов.",
    )
    ignored_negative_tags = models.TextField(
        blank=True,
        default="worst quality, low quality, bad anatomy, bad hands, text, error, missing fingers, extra digit, fewer digits, cropped, jpeg artifacts, signature, watermark, username, blurry",
        verbose_name="Игнорируемые отрицательные теги",
        help_text="Через запятую. Эти теги не учитываются в статистике отрицательных промптов.",
    )
    show_mature = models.BooleanField(
        default=False,
        verbose_name="Показывать mature-контент",
        help_text="Если включено, mature/NSFW-арты отображаются в галереях и поиске.",
    )
    mature_tags = models.TextField(
        blank=True,
        default=(
            "nsfw, nude, naked, nipples, areola, pussy, vagina, penis, cock, dick, "
            "cum, semen, ejaculation, sex, intercourse, blowjob, handjob, footjob, "
            "titfuck, paizuri, anal, dildo, vibrator, masturbation, fingering, hentai, "
            "explicit, uncensored, topless, bottomless, erotic, porn, cumshot, "
            "creampie, gangbang, threesome, bdsm, bondage, guro, gore, blood"
        ),
        verbose_name="Mature / NSFW теги",
        help_text="Через запятую. Если хотя бы один из этих тегов есть в positive-промпте, арт помечается как mature.",
    )
    convert_to_jpg = models.BooleanField(
        default=True,
        verbose_name="Конвертировать оригиналы в JPG",
        help_text="Если включено, загруженные оригиналы конвертируются в JPG для экономии места.",
    )

    class Meta:
        verbose_name = "Настройки"
        verbose_name_plural = "Настройки"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "Settings":
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @staticmethod
    def _parse_tags(raw_text: str | None) -> set[str]:
        if not raw_text:
            return set()
        return {tag.strip().lower() for tag in raw_text.split(",") if tag.strip()}

    @property
    def ignored_positive_set(self) -> set[str]:
        return self._parse_tags(self.ignored_positive_tags)

    @property
    def ignored_negative_set(self) -> set[str]:
        return self._parse_tags(self.ignored_negative_tags)

    @property
    def mature_tags_set(self) -> set[str]:
        return self._parse_tags(self.mature_tags)
