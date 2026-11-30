from datetime import timedelta
from collections import Counter
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.cache import cache
from django.db.models import Avg, Case, CharField, Count, F, Value, When
from django.db.models.functions import TruncDate
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView

from apps.accounts.models import User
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


def get_overview_cache_key(user_id: int) -> str:
    return f"overview_stats_user_{user_id}"


class OverviewView(LoginRequiredMixin, TemplateView):
    template_name = "core/overview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Overview")
        user: User = self.request.user  # type: ignore
        artworks_qs = Artwork.objects.filter(user=user)

        cache_key = get_overview_cache_key(user.id)  # type: ignore
        cached_stats = cache.get(cache_key)

        if cached_stats is None:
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
                (p[0] for p in prompts_data), user.ignored_positive_set, limit=10
            )
            neg_labels, neg_counts = extract_top_tags(
                (p[1] for p in prompts_data), user.ignored_negative_set, limit=10
            )

            cached_stats = {
                "total_artworks": averages["total"],
                "total_galleries": Gallery.objects.filter(user=user).count(),
                "total_notes": Note.objects.filter(user=user).count(),
                "total_models": total_models,
                "avg_steps": (
                    round(averages["avg_steps"], 1) if averages["avg_steps"] else None
                ),
                "avg_cfg": (
                    round(averages["avg_cfg"], 1) if averages["avg_cfg"] else None
                ),
                "chart_data": {
                    "libraryUrl": reverse("library:index"),
                    "models": {
                        "label": str(_("Artworks")),
                        "labels": [item["model_name"] for item in top_models],
                        "data": [item["count"] for item in top_models],
                    },
                    "activity": {
                        "label": str(_("Uploaded")),
                        "labels": activity_labels,
                        "data": activity_counts,
                    },
                    "aspect": {
                        "labels": [
                            str(_("Portrait")),
                            str(_("Landscape")),
                            str(_("Square")),
                        ],
                        "data": [
                            aspect_map.get("portrait", 0),
                            aspect_map.get("landscape", 0),
                            aspect_map.get("square", 0),
                        ],
                    },
                    "posTags": {
                        "label": str(_("Uses")),
                        "labels": pos_labels,
                        "data": pos_counts,
                    },
                    "negTags": {
                        "label": str(_("Uses")),
                        "labels": neg_labels,
                        "data": neg_counts,
                    },
                },
            }
            cache.set(cache_key, cached_stats, timeout=3600)

        context.update(cached_stats)
        context["recent_artworks"] = artworks_qs.order_by("-uploaded_at")[:5]
        return context


class AboutView(TemplateView):
    template_name = "core/about.html"
