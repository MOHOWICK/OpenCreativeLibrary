import logging
from django.core.cache import cache
from django.conf import settings
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from pathlib import Path

from apps.accounts.models import User
from .models import Artwork, Gallery, Note

logger = logging.getLogger(__name__)


def delete_file_and_empty_parents(file_field, stop_dir_name: str):
    """Удаляет файл и пустые родительские директории вплоть до stop_dir_name."""
    if not file_field:
        return

    file_name = file_field.name

    try:
        file_path = Path(file_field.path).resolve()
    except (ValueError, NotImplementedError):
        file_field.delete(save=False)
        logger.info("Deleted remote storage file '%s'", file_name)
        return

    file_field.delete(save=False)
    logger.info("Deleted file '%s'", file_name)

    current_dir = file_path.parent
    media_root = Path(settings.MEDIA_ROOT).resolve()
    removed_dirs = []

    while current_dir != media_root and current_dir.name != stop_dir_name:
        try:
            current_dir.rmdir()
            removed_dirs.append(current_dir.name)
            current_dir = current_dir.parent
        except OSError:
            break

    if removed_dirs:
        logger.debug(
            "Removed empty directories for '%s': %s",
            stop_dir_name,
            "/".join(reversed(removed_dirs)),
        )


@receiver(post_delete, sender=Artwork)
def delete_files_on_artwork_delete(sender, instance, **kwargs):
    """
    Удаляет физические файлы с диска при удалении записи Artwork.
    Срабатывает при удалении через сайт, через админку или через код.
    """
    logger.info(
        "Artwork '%s' (user: %s) deleted from DB. Cleaning up files...",
        instance.hash,
        instance.user_id,
    )
    if instance.original_file:
        delete_file_and_empty_parents(instance.original_file, stop_dir_name="originals")
    if instance.thumbnail_file:
        delete_file_and_empty_parents(instance.thumbnail_file, stop_dir_name="thumbs")


def invalidate_overview_cache(user_id: int) -> None:
    cache.delete(f"overview_stats_user_{user_id}")


@receiver([post_save, post_delete], sender=Artwork)
def on_artwork_change(sender, instance, **kwargs):
    invalidate_overview_cache(instance.user_id)


@receiver([post_save, post_delete], sender=Gallery)
def on_gallery_change(sender, instance, **kwargs):
    invalidate_overview_cache(instance.user_id)


@receiver([post_save, post_delete], sender=Note)
def on_note_change(sender, instance, **kwargs):
    invalidate_overview_cache(instance.user_id)


@receiver(post_save, sender=User)
def on_user_settings_change(sender, instance, **kwargs):
    # Сбрасываем кеш, если пользователь обновил стоп-теги в настройках
    invalidate_overview_cache(instance.id)
