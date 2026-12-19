import logging
from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import generic

from ..models import Gallery
from ..forms import GalleryForm

logger = logging.getLogger(__name__)


class ListView(generic.ListView):
    model = Gallery
    template_name = "library/gallery/list.html"
    context_object_name = "galleries"

    def get_queryset(self):
        return (
            Gallery.objects.all()
            .annotate(artworks_count=Count("artworks"))
            .select_related("cover")
            .order_by("name")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Галереи"
        return context


class CreateView(generic.CreateView):
    model = Gallery
    form_class = GalleryForm
    template_name = "library/gallery/create_or_edit.html"
    success_url = reverse_lazy("library:gallery_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Новая галерея"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Галерея успешно создана")
        return super().form_valid(form)


class UpdateView(generic.UpdateView):
    model = Gallery
    form_class = GalleryForm
    template_name = "library/gallery/create_or_edit.html"
    success_url = reverse_lazy("library:gallery_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактирование галереи"
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        if request.POST.get("action") == "remove_cover":
            self.object.cover = None
            self.object.save(update_fields=["cover"])
            messages.success(
                request, "Превью галереи удалено (сам арт сохранён в библиотеке)."
            )
            return redirect(request.path)

        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "Галереи обновлена")
        return super().form_valid(form)


class DeleteView(generic.DeleteView):
    model = Gallery
    success_url = reverse_lazy("library:gallery_list")

    def post(self, request, *args, **kwargs):
        messages.success(
            self.request,
            "Галерея удалена. Арты которые были внутри остаются в вашей библиотеке.",
        )
        return super().post(request, *args, **kwargs)
