from io import BytesIO
from typing import Any
from PIL import Image
from ulid import ULID

from apps.core.models import Settings
from .comfyui_parser import ComfyUIParserService
from .image_processor import ImageProcessorService
from .moderation import ContentModerationService


class ArtworkImportService:
    """Координирует парсинг, модерацию и обработку загружаемого арта."""

    @classmethod
    def process_and_save(cls, uploaded_file, user) -> dict[str, Any]:
        uploaded_file.seek(0)
        raw_bytes = uploaded_file.read()
        img = Image.open(BytesIO(raw_bytes))
        settings = Settings.load()

        # 1. Парсим метаданные ComfyUI до манипуляций с изображением
        comfy_data = ComfyUIParserService.extract(img)

        # 2. Обрабатываем изображение (с учётом настройки convert_to_jpg)
        ulid_str = str(ULID())
        media_data = ImageProcessorService.process(
            img=img,
            raw_bytes=raw_bytes,
            original_filename=getattr(uploaded_file, "name", ""),
            file_slug=ulid_str,
            convert_to_jpg=settings.convert_to_jpg,
        )

        # 3. Проверяем на mature-контент
        positive_prompt = comfy_data.get("positive_prompt") or ""
        is_mature = ContentModerationService.is_mature(
            positive_prompt=positive_prompt,
            mature_tags=settings.mature_tags_set,
        )

        return {
            "author": user,
            "hash": ulid_str,
            **media_data,
            "positive_prompt": positive_prompt,
            "negative_prompt": comfy_data.get("negative_prompt") or "",
            "model_name": comfy_data.get("model_name"),
            "seed": comfy_data.get("seed"),
            "steps": comfy_data.get("steps"),
            "cfg_scale": comfy_data.get("cfg_scale"),
            "is_mature": is_mature,
        }
