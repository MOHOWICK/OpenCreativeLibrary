import logging
from typing import cast
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View, generic

from apps.accounts.models import User
from ..models import Artwork
from ..forms import BatchUploadForm
from ..services import ArtworkImportService

logger = logging.getLogger(__name__)


class ListView(LoginRequiredMixin, generic.ListView):
    model = Artwork
    template_name = "library/artwork/list.html"
    context_object_name = "artworks"

    def get_paginate_by(self, queryset):
        return cast(User, self.request.user).items_per_page

    def get_queryset(self):
        user = cast(User, self.request.user)
        qs = Artwork.objects.filter(author=user).order_by("-created_at")
        if user.mature_filter_mode == User.MatureFilterMode.HIDE:
            qs = qs.filter(is_mature=False)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Арты"
        return context

    def get_template_names(self):
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return ["library/artwork/partials/_items.html"]
        return [self.template_name]


class BatchUploadView(LoginRequiredMixin, View):
    raise_exception = True

    def post(self, request, *args, **kwargs):
        form = BatchUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return JsonResponse({"status": False, "errors": form.errors}, status=400)
        uploaded_file = form.cleaned_data["file"]

        try:
            data = ArtworkImportService.process_and_save(
                uploaded_file,
                user=request.user,
            )
            artwork = Artwork.objects.create(**data)

            return JsonResponse({"status": True, "hash": artwork.hash})
        except Exception as e:
            logger.exception("Error processing uploaded artwork")
            return JsonResponse({"status": False, "error": str(e)}, status=500)
