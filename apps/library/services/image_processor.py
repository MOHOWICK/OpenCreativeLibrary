from io import BytesIO
from pathlib import Path
from django.core.files.base import ContentFile
from PIL import Image, ImageOps


class ImageProcessorService:
    """Отвечает за конвертацию форматов, размеры и создание миниатюр."""

    THUMBNAIL_SIZE = (600, 600)
    THUMBNAIL_QUALITY = 82
    JPEG_QUALITY = 88

    @classmethod
    def process(
        cls,
        img: Image.Image,
        raw_bytes: bytes,
        original_filename: str,
        file_slug: str,
        convert_to_jpg: bool,
    ) -> dict:
        img = ImageOps.exif_transpose(img)
        width, height = img.size
        rgb_img = cls._to_rgb(img)

        original_file = cls._build_original_file(
            rgb_img=rgb_img,
            raw_bytes=raw_bytes,
            original_filename=original_filename,
            img_format=img.format,
            file_slug=file_slug,
            convert_to_jpg=convert_to_jpg,
        )
        thumbnail_file = cls._build_thumbnail(rgb_img, file_slug)

        return {
            "original_file": original_file,
            "thumbnail_file": thumbnail_file,
            "width": width,
            "height": height,
        }

    @classmethod
    def _build_original_file(
        cls,
        rgb_img: Image.Image,
        raw_bytes: bytes,
        original_filename: str,
        img_format: str | None,
        file_slug: str,
        convert_to_jpg: bool,
    ) -> ContentFile:
        if convert_to_jpg:
            out = BytesIO()
            rgb_img.save(out, format="JPEG", quality=cls.JPEG_QUALITY, optimize=True)
            return ContentFile(out.getvalue(), name=f"{file_slug}.jpg")

        ext = Path(original_filename).suffix.lower()
        if ext not in {".png", ".jpg", ".jpeg", ".webp"}:
            ext = f".{(img_format or 'png').lower()}"
        return ContentFile(raw_bytes, name=f"{file_slug}{ext}")

    @classmethod
    def _build_thumbnail(cls, rgb_img: Image.Image, file_slug: str) -> ContentFile:
        out = BytesIO()
        thumb = rgb_img.copy()
        thumb.thumbnail(cls.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
        thumb.save(out, format="WEBP", quality=cls.THUMBNAIL_QUALITY, method=4)
        return ContentFile(out.getvalue(), name=f"{file_slug}.webp")

    @staticmethod
    def _to_rgb(img: Image.Image) -> Image.Image:
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            rgba = img.convert("RGBA")
            background.paste(rgba, mask=rgba.split()[-1])
            return background
        if img.mode != "RGB":
            return img.convert("RGB")
        return img
