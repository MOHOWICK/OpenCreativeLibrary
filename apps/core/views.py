from typing import cast

from django.views.generic import TemplateView
from django.db.models import Avg, Count

from apps.library.models import Artwork
from apps.accounts.models import User


class IndexView(TemplateView):
    def get_template_names(self):
        if self.request.user.is_authenticated:
            return ["core/dashboard.html"]
        return ["core/landing.html"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if not self.request.user.is_authenticated:
            return context

        user = cast(User, self.request.user)
        artworks_qs = Artwork.objects.filter(author=user)

        # 1. KPI и средние параметры (одним запросом)
        averages = artworks_qs.aggregate(
            total=Count("id"),
            avg_steps=Avg("steps"),
            avg_cfg=Avg("cfg_scale"),
        )
        # Обновление context
        context.update(
            {
                "total_artworks": averages["total"],
                "total_avg_steps": (
                    round(averages["avg_steps"], 1)
                    if averages["avg_steps"] is not None
                    else None
                ),
                "total_avg_cfg": (
                    round(averages["avg_cfg"], 1)
                    if averages["avg_cfg"] is not None
                    else None
                ),
                "recent_artworks": artworks_qs.order_by("-created_at")[:6],
            }
        )
        return context
