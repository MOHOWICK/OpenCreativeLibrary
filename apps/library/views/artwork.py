import logging
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _, gettext as __
from django.views import View, generic

from ..models import Gallery, Artwork
from ..forms import ArtworkUpdateForm, BatchUploadForm
from ..services import ImageService

logger = logging.getLogger(__name__)


class IndexView(LoginRequiredMixin, generic.ListView):
    model = Artwork
    template_name = "library/artwork/list.html"
    context_object_name = "artworks"
    paginate_by = 50

    def get_queryset(self):
        queryset = (
            Artwork.objects.filter(user=self.request.user)
            .prefetch_related("galleries")
            .order_by("-uploaded_at")
        )

        # 1. Фильтр по тегам / словам через запятую
        query = self.request.GET.get("q", "").strip()
        if query:
            search_terms = [term.strip() for term in query.split(",") if term.strip()]
            for term in search_terms:
                if term.startswith("-") and len(term) > 1:
                    clean_term = term[1:].strip()
                    if clean_term:
                        queryset = queryset.exclude(
                            Q(positive_prompt__icontains=clean_term)
                            | Q(negative_prompt__icontains=clean_term)
                        )
                else:
                    queryset = queryset.filter(
                        Q(positive_prompt__icontains=term)
                        | Q(negative_prompt__icontains=term)
                    )

        # 2. Фильтр по галерее
        gallery_filter = self.request.GET.get("gallery", "").strip()
        if gallery_filter:
            queryset = queryset.filter(galleries__id=gallery_filter).distinct()

        # 3. Фильтр по модели
        model_filter = self.request.GET.get("model", "").strip()
        if model_filter:
            queryset = queryset.filter(model_name=model_filter)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Заголовок
        page_obj = context.get("page_obj")
        title = _("Artwork's Library")
        if page_obj and page_obj.number > 1:
            title = _("%(title)s — Page %(num)s") % {
                "title": title,
                "num": page_obj.number,
            }

        context["title"] = title

        # Текущие значения фильтров для формы, бейджей и пагинации
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_model"] = self.request.GET.get("model", "").strip()
        context["current_gallery"] = self.request.GET.get("gallery", "").strip()

        # Списки для выпадающих селектов
        context["models"] = (
            Artwork.objects.filter(user=user)
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )
        context["galleries"] = Gallery.objects.filter(user=user).order_by("name")

        # Умная пагинация с многоточиями
        page_obj = context.get("page_obj")
        if page_obj:
            context["elided_page_range"] = page_obj.paginator.get_elided_page_range(
                number=page_obj.number,
                on_each_side=1,
                on_ends=1,
            )

        context["available_models"] = (
            Artwork.objects.filter(user=self.request.user)
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )
        return context

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        artwork_ids = request.POST.getlist("artwork_ids")

        if not artwork_ids:
            return redirect(request.get_full_path())
        artworks_qs = Artwork.objects.filter(user=request.user, pk__in=artwork_ids)

        if action == "delete":
            deleted_count, _ = artworks_qs.delete()
            messages.success(
                request,
                __("Deleted %(count)s artwork(s) and freed disk space.")
                % {"count": deleted_count},
            )

        elif action in ("add_to_gallery", "remove_from_gallery"):
            gallery_id = request.POST.get("gallery_id")
            if not gallery_id:
                messages.warning(request, __("Please choose a gallery first."))
                return redirect(request.get_full_path())

            gallery = get_object_or_404(Gallery, pk=gallery_id, user=request.user)
            valid_ids = list(artworks_qs.values_list("id", flat=True))

            if action == "add_to_gallery":
                through_model = Gallery.artworks.through
                through_model.objects.bulk_create(
                    [
                        through_model(gallery_id=gallery.pk, artwork_id=art_id)
                        for art_id in valid_ids
                    ],
                    ignore_conflicts=True,
                )
                messages.success(
                    request,
                    __("Added %(count)s artwork(s) to «%(gallery)s».")
                    % {
                        "count": len(valid_ids),
                        "gallery": gallery.name,
                    },
                )
            else:
                gallery.artworks.remove(*valid_ids)
                messages.success(
                    request,
                    __("Removed %(count)s artwork(s) from «%(gallery)s».")
                    % {
                        "count": len(valid_ids),
                        "gallery": gallery.name,
                    },
                )

        return redirect(request.get_full_path())


class ArtworkBatchUploadView(LoginRequiredMixin, View):
    raise_exception = True

    def post(self, request, *args, **kwargs):
        form = BatchUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return JsonResponse({"status": False, "errors": form.errors}, status=400)
        uploaded_file = form.cleaned_data["file"]

        try:
            data = ImageService.process_and_save(uploaded_file)
            artwork = Artwork.objects.create(user=request.user, **data)

            return JsonResponse({"status": True, "hash": artwork.hash})
        except Exception as e:
            logger.exception("Error processing uploaded artwork")
            return JsonResponse({"status": False, "error": str(e)}, status=500)


class ArtworkDetailView(LoginRequiredMixin, generic.DetailView):
    model = Artwork
    template_name = "library/artwork/detail.html"
    context_object_name = "artwork"
    object: Artwork
    slug_field = "hash"
    slug_url_kwarg = "hash"

    def get_queryset(self):
        return (
            Artwork.objects.filter(user=self.request.user)
            .select_related("user")
            .prefetch_related("galleries")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_artwork = self.object
        context["title"] = f"Artwork {current_artwork.hash[:10]}"

        # Соседние арты
        context["prev_artwork"] = (
            Artwork.objects.filter(
                user=self.request.user, uploaded_at__gt=current_artwork.uploaded_at
            )
            .order_by("uploaded_at")
            .only("hash")
            .first()
        )
        context["next_artwork"] = (
            Artwork.objects.filter(
                user=self.request.user, uploaded_at__lt=current_artwork.uploaded_at
            )
            .order_by("-uploaded_at")
            .only("hash")
            .first()
        )

        return context


class ArtworkUpdateView(LoginRequiredMixin, generic.UpdateView):
    model = Artwork
    form_class = ArtworkUpdateForm
    template_name = "library/artwork/edit.html"
    context_object_name = "artwork"
    object: Artwork

    def get_object(self, queryset=None):
        artwork = get_object_or_404(
            Artwork.objects.select_related("user"),
            hash=self.kwargs.get("hash"),
        )
        if artwork.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied(
                _("You do not have permission to edit this artwork.")
            )
        return artwork

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.get_object().user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Edit Artwork")
        return context

    def form_valid(self, form):
        messages.success(self.request, _("Artwork metadata updated."))
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("library:artwork_detail", kwargs={"hash": self.object.hash})


class ArtworkDeleteView(LoginRequiredMixin, generic.DeleteView):
    model = Artwork
    success_url = reverse_lazy("library:index")

    def get_object(self, queryset=None):
        artwork = get_object_or_404(
            Artwork.objects.select_related("user"),
            hash=self.kwargs.get("hash"),
        )

        if artwork.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied(
                _("You do not have permission to delete this artwork.")
            )

        return artwork

    def post(self, request, *args, **kwargs):
        messages.success(
            self.request,
            _("Artwork deleted and disk space freed."),
        )
        return super().post(request, *args, **kwargs)
