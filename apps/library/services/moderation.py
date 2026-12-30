import re
from collections.abc import Iterable


class ContentModerationService:
    """Определяет наличие mature/NSFW-контента по тексту промпта."""

    @classmethod
    def is_mature(cls, positive_prompt: str | None, mature_tags: Iterable[str]) -> bool:
        if not positive_prompt:
            return False

        # Нормализуем теги из настроек (заменяем _ на пробел и убираем пустые)
        normalized_tags = {
            tag.strip().lower().replace("_", " ")
            for tag in mature_tags
            if tag and tag.strip()
        }
        if not normalized_tags:
            return False

        pattern = re.compile(
            r"\b(?:"
            + "|".join(
                re.escape(t) for t in sorted(normalized_tags, key=len, reverse=True)
            )
            + r")\b",
            re.IGNORECASE,
        )

        normalized_prompt = positive_prompt.replace("_", " ")
        return bool(pattern.search(normalized_prompt))
