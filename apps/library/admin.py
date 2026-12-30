from django.contrib import admin
from django.utils.html import format_html

from .models import Artwork


@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    list_display = (
        "preview_thumb",
        "short_hash",
        "author",
        "model_name",
        "dimensions",
        "is_mature",
        "created_at",
    )
    list_display_links = ("preview_thumb", "short_hash")
    list_filter = (
        ("author", admin.RelatedOnlyFieldListFilter),
        "is_mature",
        "model_name",
        "created_at",
    )
    list_select_related = ("author",)
    search_fields = ("^hash", "model_name", "positive_prompt", "negative_prompt")
    list_per_page = 25
    date_hierarchy = "created_at"
    autocomplete_fields = ("author",)

    readonly_fields = (
        "preview_large",
        "hash",
        "dimensions",
        "width",
        "height",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "author",
                    "hash",
                    "is_mature",
                    "preview_large",
                    "dimensions",
                    "original_file",
                    "thumbnail_file",
                )
            },
        ),
        (
            "Параметры генерации",
            {
                "fields": (
                    ("model_name", "seed", "steps", "cfg_scale"),
                    (
                        "positive_prompt",
                        "negative_prompt",
                    ),
                )
            },
        ),
        (
            "Системная информация",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    actions = ("mark_as_mature", "mark_as_sfw")

    @admin.display(description="Превью")
    def preview_thumb(self, obj: Artwork) -> str:
        file_field = obj.thumbnail_file or obj.original_file
        if not file_field:
            return "—"
        return format_html(
            '<img src="{}" style="width: 48px; height: 48px; object-fit: cover; border-radius: 6px;" loading="lazy" />',
            file_field.url,
        )

    @admin.display(description="Предпросмотр")
    def preview_large(self, obj: Artwork) -> str:
        file_field = obj.thumbnail_file or obj.original_file
        if not file_field:
            return "Нет изображения"
        return format_html(
            '<img src="{}" style="max-width: 320px; max-height: 320px; border-radius: 8px;" />',
            file_field.url,
        )

    @admin.display(description="Хеш", ordering="hash")
    def short_hash(self, obj: Artwork) -> str:
        return obj.hash[:10]

    @admin.display(description="Размер")
    def dimensions(self, obj: Artwork) -> str:
        if obj.width and obj.height:
            return f"{obj.width}×{obj.height}"
        return "—"

    @admin.action(description="Пометить выбранные арты как 18+ (Mature)")
    def mark_as_mature(self, request, queryset):
        updated = queryset.update(is_mature=True)
        self.message_user(request, f"Помечено как 18+: {updated} шт.")

    @admin.action(description="Снять отметку 18+ (SFW)")
    def mark_as_sfw(self, request, queryset):
        updated = queryset.update(is_mature=False)
        self.message_user(request, f"Переведено в SFW: {updated} шт.")
