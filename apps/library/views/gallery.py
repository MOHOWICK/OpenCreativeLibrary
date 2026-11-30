import logging
from django.db.models import Count, Prefetch
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from ..models import Gallery, Artwork
from ..forms import GalleryForm

logger = logging.getLogger(__name__)


class GalleryListView(LoginRequiredMixin, ListView):
    model = Gallery
    template_name = "library/gallery/list.html"
    context_object_name = "galleries"

    def get_queryset(self):
        cover_prefetch = Prefetch(
            "artworks",
            queryset=Artwork.objects.select_related("user").order_by("-uploaded_at"),
            to_attr="prefetched_artworks",
        )
        return (
            Gallery.objects.filter(user=self.request.user)
            .annotate(artworks_count=Count("artworks"))
            .prefetch_related(cover_prefetch)
            .order_by("name")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Galleries")
        return context


class GalleryCreateView(LoginRequiredMixin, CreateView):
    model = Gallery
    form_class = GalleryForm
    template_name = "library/gallery/create_or_edit.html"
    success_url = reverse_lazy("library:gallery_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Create Gallery")
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, _("Gallery created successfully."))
        return super().form_valid(form)


class GalleryUpdateView(LoginRequiredMixin, UpdateView):
    model = Gallery
    form_class = GalleryForm
    template_name = "library/gallery/create_or_edit.html"
    success_url = reverse_lazy("library:gallery_list")

    def get_queryset(self):
        return Gallery.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Edit Gallery")
        return context

    def form_valid(self, form):
        messages.success(self.request, _("Gallery updated."))
        return super().form_valid(form)


class GalleryDeleteView(LoginRequiredMixin, DeleteView):
    model = Gallery
    success_url = reverse_lazy("library:gallery_list")

    def get_queryset(self):
        return Gallery.objects.filter(user=self.request.user)

    def post(self, request, *args, **kwargs):
        messages.success(
            self.request, _("Gallery deleted. Artworks inside remain in your library.")
        )
        return super().post(request, *args, **kwargs)
