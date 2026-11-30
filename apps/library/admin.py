import logging
from django.contrib import admin
from django.core.files.uploadedfile import UploadedFile
from django.db.models.aggregates import Count
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Artwork, Gallery, Note
from .services import ImageService

logger = logging.getLogger(__name__)


@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    date_hierarchy = "uploaded_at"
    exclude = ("thumbnail_file",)
    fieldsets = (
        (
            _("Basic Information"),
            {"fields": ("user", "hash")},
        ),
        (
            _("Generation Parameters"),
            {
                "fields": ("model_name", "seed", "steps", "cfg_scale", "image_size"),
                "classes": ("collapse",),
            },
        ),
        (
            _("Prompts"),
            {
                "fields": ("positive_prompt", "negative_prompt"),
                "classes": ("wide", "collapse"),
            },
        ),
        (
            _("Files and Dates"),
            {
                "fields": (
                    "original_file",
                    "image_preview",
                    "uploaded_at",
                    "updated_at",
                ),
            },
        ),
    )
    list_display = (
        "hash",
        "thumbnail_preview",
        "user",
        "model_name",
        "image_size",
        "uploaded_at",
    )
    list_display_links = ("hash", "thumbnail_preview")
    list_filter = (
        "user",
        "model_name",
        "uploaded_at",
    )
    list_select_related = ("user",)
    readonly_fields = (
        "hash",
        "uploaded_at",
        "updated_at",
        "image_preview",
        "image_size",
    )
    save_on_top = True
    search_fields = ("hash", "positive_prompt", "negative_prompt")
    search_help_text = _("Search by hash, positive, and negative prompts")
    show_full_result_count = False

    # Custom Displays
    @admin.display(description=_("Preview"))
    def image_preview(self, obj):
        if obj.thumbnail_file:
            return format_html(
                '<img src="{}" style="max-height: 200px; border-radius: 8px;" alt="{}"/>',
                obj.thumbnail_file.url,
                obj.hash,
            )
        return _("No image")

    @admin.display(description=_("Preview"))
    def thumbnail_preview(self, obj):
        if obj.thumbnail_file:
            return format_html(
                '<img src="{}" width="50" height="50" '
                'style="object-fit: cover; border-radius: 8px;" '
                'loading="lazy" alt="{}"/>',
                obj.thumbnail_file.url,
                obj.hash,
            )
        return "—"

    @admin.display(description=_("Dimensions"))
    def image_size(self, obj):
        if obj.width and obj.height:
            return f"{obj.width}x{obj.height}"
        return "—"

    @admin.display(description=_("Hash (ULID)"))
    def short_hash(self, obj):
        if obj.hash:
            return f"{obj.hash[:8]}..."
        return "—"

    def save_model(self, request, obj, form, change):
        uploaded_file = form.cleaned_data.get("original_file")

        if isinstance(uploaded_file, UploadedFile):
            action_type = "replacing image for" if change else "creating new"
            logger.info(
                "Admin '%s' is %s artwork (file: '%s', size: %d bytes)",
                request.user.username,
                action_type,
                uploaded_file.name,
                uploaded_file.size,
            )
            try:
                processed_data = ImageService.process_and_save(uploaded_file)
            except Exception:
                logger.exception(
                    "Failed to process uploaded image '%s' by user '%s'",
                    uploaded_file.name,
                    request.user.username,
                )
                raise

            if change and obj.hash:
                processed_data["hash"] = obj.hash
                old_obj = Artwork.objects.filter(pk=obj.pk).first()
                if old_obj:
                    if old_obj.original_file:
                        old_obj.original_file.delete(save=False)
                    if old_obj.thumbnail_file:
                        old_obj.thumbnail_file.delete(save=False)
                    logger.info("Deleted old files for artwork hash '%s'", obj.hash)

            for field, value in processed_data.items():
                setattr(obj, field, value)

            obj.is_ai_generated = (
                obj.is_ai_generated or processed_data["is_ai_generated"]
            )

            logger.info(
                "Processed artwork '%s' (%dx%d, AI: %s, model: %s)",
                obj.hash,
                obj.width or 0,
                obj.height or 0,
                obj.is_ai_generated,
                obj.model_name or "N/A",
            )

        if not obj.user_id:
            obj.user = request.user

        super().save_model(request, obj, form, change)


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    save_on_top = True
    show_full_result_count = False
    list_display = ("name", "user", "artworks_count", "created_at", "updated_at")
    list_filter = ("created_at", "user")
    search_fields = ("name", "description", "user__username")
    filter_horizontal = ("artworks",)
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("name",)

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("user")
            .annotate(_artworks_count=Count("artworks"))
        )

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "artworks":
            kwargs["queryset"] = Artwork.objects.select_related("user")
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    @admin.display(description=_("Artworks"), ordering="_artworks_count")
    def artworks_count(self, obj):
        return obj._artworks_count


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "model_name",
        "is_pinned",
        "user",
        "updated_at",
    )
    list_filter = (
        "category",
        "is_pinned",
        "model_name",
        "created_at",
    )
    list_editable = ("is_pinned",)
    search_fields = (
        "title",
        "content",
        "positive_prompt",
        "negative_prompt",
        "model_name",
    )
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {
                "fields": ("user", "title", "category", "is_pinned", "content"),
            },
        ),
        (
            _("Prompts & Model"),
            {
                "fields": ("model_name", "positive_prompt", "negative_prompt"),
                "classes": ("collapse",),
            },
        ),
        (
            _("Timestamps"),
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
