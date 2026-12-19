import sqlite3
import io
from contextlib import closing
from collections import Counter
from datetime import timedelta
from django.conf import settings
from django.contrib import messages
from django.db.models import Avg, Case, CharField, Count, F, Value, When
from django.db.models.functions import TruncDate
from django.http import FileResponse
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import generic
from pathlib import Path

from .models import Settings
from .forms import SettingsForm
from apps.library.models import Artwork, Gallery, Note


def extract_top_tags(
    prompts, ignored_tags: set[str], limit: int = 10
) -> tuple[list[str], list[int]]:
    counter = Counter()
    for prompt in prompts:
        if not prompt:
            continue
        for raw_tag in prompt.split(","):
            tag = raw_tag.strip().strip("()[]").split(":")[0].strip().lower()
            if tag and len(tag) > 1 and tag not in ignored_tags:
                counter[tag] += 1

    most_common = counter.most_common(limit)
    return [item[0] for item in most_common], [item[1] for item in most_common]


class OverviewView(generic.TemplateView):
    template_name = "core/overview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Обзор"
        artworks_qs = Artwork.objects.all()
        app_settings = Settings.load()

        # 1. KPI и средние параметры (одним запросом)
        averages = artworks_qs.aggregate(
            total=Count("id"),
            avg_steps=Avg("steps"),
            avg_cfg=Avg("cfg_scale"),
        )
        total_models = (
            artworks_qs.exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values("model_name")
            .distinct()
            .count()
        )

        # 2. Топ-10 моделей
        top_models = (
            artworks_qs.exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values("model_name")
            .annotate(count=Count("id"))
            .order_by("-count", "model_name")[:10]
        )

        # 3. Последние 15 дней
        days_count = 15
        start_date = timezone.localdate() - timedelta(days=days_count - 1)

        daily_stats = (
            artworks_qs.filter(uploaded_at__date__gte=start_date)
            .annotate(day=TruncDate("uploaded_at"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        daily_map = {item["day"]: item["count"] for item in daily_stats}

        activity_labels = []
        activity_counts = []
        for i in range(days_count):
            current_day = start_date + timedelta(days=i)
            activity_labels.append(current_day.strftime("%d.%m"))
            activity_counts.append(daily_map.get(current_day, 0))

        # 4. Соотношение сторон
        aspect_stats = (
            artworks_qs.filter(width__isnull=False, height__isnull=False)
            .annotate(
                orientation=Case(
                    When(width__gt=F("height"), then=Value("landscape")),
                    When(width__lt=F("height"), then=Value("portrait")),
                    default=Value("square"),
                    output_field=CharField(),
                )
            )
            .values("orientation")
            .annotate(count=Count("id"))
        )
        aspect_map = {item["orientation"]: item["count"] for item in aspect_stats}

        # 5. Топ-10 тегов для Chart.js
        prompts_data = list(
            artworks_qs.values_list("positive_prompt", "negative_prompt")[:2000]
        )
        pos_labels, pos_counts = extract_top_tags(
            (p[0] for p in prompts_data),
            app_settings.ignored_positive_set,
            limit=10,
        )
        neg_labels, neg_counts = extract_top_tags(
            (p[1] for p in prompts_data),
            app_settings.ignored_negative_set,
            limit=10,
        )

        context.update(
            {
                "total_artworks": averages["total"],
                "total_galleries": Gallery.objects.count(),
                "total_notes": Note.objects.count(),
                "total_models": total_models,
                "avg_steps": (
                    round(averages["avg_steps"], 1) if averages["avg_steps"] else None
                ),
                "avg_cfg": (
                    round(averages["avg_cfg"], 1) if averages["avg_cfg"] else None
                ),
                "chart_data": {
                    "libraryUrl": reverse("library:artwork_list"),
                    "models": {
                        "label": "Арты",
                        "labels": [item["model_name"] for item in top_models],
                        "data": [item["count"] for item in top_models],
                    },
                    "activity": {
                        "label": "Загруженно",
                        "labels": activity_labels,
                        "data": activity_counts,
                    },
                    "aspect": {
                        "labels": ["Вертикальные", "Горизонтальные", "Квадратные"],
                        "data": [
                            aspect_map.get("portrait", 0),
                            aspect_map.get("landscape", 0),
                            aspect_map.get("square", 0),
                        ],
                    },
                    "posTags": {
                        "label": "Использований",
                        "labels": pos_labels,
                        "data": pos_counts,
                    },
                    "negTags": {
                        "label": "Использований",
                        "labels": neg_labels,
                        "data": neg_counts,
                    },
                },
            }
        )
        context["recent_artworks"] = artworks_qs.order_by("-uploaded_at")[:6]
        return context


class SettingsUpdateView(generic.UpdateView):
    model = Settings
    form_class = SettingsForm
    template_name = "core/settings.html"
    success_url = reverse_lazy("settings")

    def get_object(self, queryset=None):
        return Settings.load()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Настройки"
        context["default_positive_tags"] = Settings._meta.get_field(
            "ignored_positive_tags"
        ).default
        context["default_negative_tags"] = Settings._meta.get_field(
            "ignored_negative_tags"
        ).default
        context["default_mature_tags"] = Settings._meta.get_field("mature_tags").default

        # Размер базы данных (+ активный WAL-файл)
        db_path = Path(settings.DATABASES["default"]["NAME"])
        wal_path = db_path.with_name(f"{db_path.name}-wal")

        db_size = db_path.stat().st_size if db_path.exists() else 0
        if wal_path.exists():
            db_size += wal_path.stat().st_size
        context["db_size"] = db_size

        # Размер папки media и количество файлов
        media_root = Path(settings.MEDIA_ROOT)
        media_size = 0
        media_count = 0
        if media_root.exists():
            for entry in media_root.rglob("*"):
                if entry.is_file():
                    media_size += entry.stat().st_size
                    media_count += 1
        context["media_count"] = media_count
        context["media_size"] = media_size

        return context

    def form_valid(self, form):
        messages.success(self.request, "Настройки успешно измененны")
        return super().form_valid(form)


class DownloadDatabaseBackupView(generic.View):
    def post(self, request, *args, **kwargs):
        db_path = Path(settings.DATABASES["default"]["NAME"])
        timestamp = timezone.localtime().strftime("%Y-%m-%d_%H-%M")
        filename = f"ocl_backup_{timestamp}.sqlite3"

        with (
            closing(sqlite3.connect(db_path)) as src_conn,
            closing(sqlite3.connect(":memory:")) as dst_conn,
        ):
            src_conn.backup(dst_conn)
            db_bytes = dst_conn.serialize()

        return FileResponse(
            io.BytesIO(db_bytes),
            as_attachment=True,
            filename=filename,
            content_type="application/x-sqlite3",
        )


class AboutView(generic.TemplateView):
    template_name = "core/about.html"
