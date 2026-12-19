import re
from collections.abc import Iterable


class PromptMixerService:
    """Сервис для парсинга, очистки от дублей и сборки чистого микса промптов."""

    BRACKETS_RE = re.compile(r"^\(+|\)+$")
    WEIGHT_RE = re.compile(r":\s*\d+(?:\.\d+)?$")

    @classmethod
    def parse_and_deduplicate(
        cls, prompts: Iterable[str | None], keep_lora: bool = True
    ) -> tuple[list[str], list[str]]:
        """Разбирает список промптов на уникальные чистые теги и LoRA-модули."""
        seen: set[str] = set()
        tags: list[str] = []
        loras: list[str] = []

        for raw_prompt in prompts:
            if not raw_prompt:
                continue

            for raw_tag in raw_prompt.split(","):
                tag = raw_tag.strip()
                if not tag:
                    continue

                if cls._is_lora(tag):
                    if keep_lora:
                        key = tag.lower()
                        if key not in seen:
                            seen.add(key)
                            loras.append(tag)
                    continue

                clean_tag = cls.clean_tag(tag)
                if not clean_tag:
                    continue

                key = clean_tag.lower()
                if key not in seen:
                    seen.add(key)
                    tags.append(clean_tag)

        return tags, loras

    @classmethod
    def build_mix_initial_data(cls, arts: Iterable) -> dict:
        """Формирует словарь initial для NoteForm на основе выбранных объектов Art."""
        arts_list = list(arts)
        if not arts_list:
            return {}

        # 1. Чистый Positive промпт
        pos_tags, loras = cls.parse_and_deduplicate(
            (getattr(a, "positive_prompt", None) for a in arts_list),
            keep_lora=True,
        )
        positive_prompt = ", ".join(pos_tags + loras)

        # 2. Чистый Negative промпт
        neg_tags, _ = cls.parse_and_deduplicate(
            (getattr(a, "negative_prompt", None) for a in arts_list),
            keep_lora=False,
        )
        negative_prompt = ", ".join(neg_tags)

        # 3. Markdown-контент со ссылками на исходные арты
        links_md: list[str] = []
        titles: list[str] = []
        for art in arts_list:
            art_title = getattr(art, "title", None) or f"Арт #{art.pk}"
            titles.append(art_title)
            art_url = cls._get_art_url(art)
            links_md.append(f"- [{art_title}]({art_url})")

        content = (
            "### 🎨 Исходные арты для микса\n"
            + "\n".join(links_md)
            + "\n\n### 💡 Заметки по генерации\n"
        )

        title = f"Микс ({len(arts_list)} артов): {', '.join(titles[:3])}"[:150]

        return {
            "title": title,
            "category": "mix",
            "positive_prompt": positive_prompt,
            "negative_prompt": negative_prompt,
            "content": content,
        }

    @classmethod
    def clean_tag(cls, tag: str) -> str:
        """Снимает внешние скобки и старые веса вида ((tag:1.25)) -> tag."""
        without_brackets = cls.BRACKETS_RE.sub("", tag).strip()
        return cls.WEIGHT_RE.sub("", without_brackets).strip()

    @staticmethod
    def _is_lora(tag: str) -> bool:
        """Проверяет, является ли тег подключением LoRA."""
        return tag.startswith("<lora:") and tag.endswith(">")

    @staticmethod
    def _get_art_url(art) -> str:
        """Возвращает URL детальной страницы арта."""
        if hasattr(art, "get_absolute_url"):
            return art.get_absolute_url()
        return f"/arts/{art.pk}/"
