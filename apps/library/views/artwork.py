import logging
import re
import random
from datetime import timedelta
from django.conf import settings as django_settings
from django.contrib import messages
from django.db.models import Q, F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View, generic

from apps.core.models import Settings
from ..models import Gallery, Artwork
from ..forms import ArtworkUpdateForm, BatchUploadForm
from ..services import ArtworkImportService

logger = logging.getLogger(__name__)

TEA_COFFEE_RE = re.compile(
    r"(?:^|[^a-zа-яё])"
    r"("
    r"tea(?:cup|pot|time|spoon|house|room|leaf|leaves|set|bag)?|"
    r"green[\s_-]?tea|black[\s_-]?tea|milk[\s_-]?tea|iced[\s_-]?tea|bubble[\s_-]?tea|boba|"
    r"matcha|chai|oolong|earl[\s_-]?grey|chamomile|"
    r"coffee(?:cup|pot|maker|shop|house|bean|beans)?|"
    r"iced[\s_-]?coffee|hot[\s_-]?coffee|black[\s_-]?coffee|"
    r"espresso|latte|cappuccino|americano|mocha|macchiato|frappuccino|flat[\s_-]?white|"
    r"cafe|café|barista|kettle|"
    r"ча[йюяеём]|чаепити[еяю]|чайник\w*|заварк\w*|"
    r"кофе\w*|кофейн\w*|латте|капучино|эспрессо|американо|раф|макиато|матча|пуэр|улун"
    r")"
    r"(?:$|[^a-zа-яё])",
    re.IGNORECASE,
)


class ListView(generic.ListView):
    model = Artwork
    template_name = "library/artwork/list.html"
    context_object_name = "artworks"
    paginate_by = 50

    def get_queryset(self):
        qs = (
            Artwork.objects.all().prefetch_related("galleries").order_by("-uploaded_at")
        )

        # 1. Фильтр по видимости
        show = self.request.GET.get("show", "").strip()
        if show == "hidden":
            qs = qs.filter(is_hidden=True)
        elif show == "all":
            pass
        else:
            qs = qs.filter(is_hidden=False)

        # 2. Фильтр по тегам / словам через запятую
        query = self.request.GET.get("q", "").strip()
        if query:
            search_terms = [term.strip() for term in query.split(",") if term.strip()]
            for term in search_terms:
                if term.startswith("-") and len(term) > 1:
                    clean_term = term[1:].strip()
                    if clean_term:
                        qs = qs.exclude(
                            Q(positive_prompt__icontains=clean_term)
                            | Q(negative_prompt__icontains=clean_term)
                        )
                else:
                    qs = qs.filter(
                        Q(positive_prompt__icontains=term)
                        | Q(negative_prompt__icontains=term)
                    )

        # 3. Фильтр по галерее
        gallery_filter = self.request.GET.get("gallery", "").strip()
        if gallery_filter.isdigit():
            qs = qs.filter(galleries__id=gallery_filter).distinct()

        # 4. Фильтр по модели
        model_filter = self.request.GET.get("model", "").strip()
        if model_filter:
            qs = qs.filter(model_name=model_filter)

        # 5. Фильтр по периоду загрузки
        period = self.request.GET.get("period", "").strip()
        if period:
            now = timezone.now()
            if period == "today":
                qs = qs.filter(uploaded_at__date=timezone.localdate())
            elif period == "week":
                qs = qs.filter(uploaded_at__gte=now - timedelta(days=7))
            elif period == "month":
                qs = qs.filter(uploaded_at__gte=now - timedelta(days=30))

        # 6. Фильтр по возрастному рейтингу (is_mature)
        rating = self.request.GET.get("rating", "").strip()
        if rating == "sfw":
            qs = qs.filter(is_mature=False)
        elif rating == "nsfw":
            qs = qs.filter(is_mature=True)

        aspect = self.request.GET.get("aspect", "").strip()
        if aspect == "portrait":
            qs = qs.filter(height__gt=F("width"))
        elif aspect == "landscape":
            qs = qs.filter(width__gt=F("height"))
        elif aspect == "square":
            qs = qs.filter(width__isnull=False, width=F("height"))

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["settings"] = Settings.load()

        # Заголовок
        page_obj = context.get("page_obj")
        title = "Арты"
        if page_obj and page_obj.number > 1:
            title = f"{title} — Стр. {page_obj.number}"

        context["title"] = title

        # Списки для выпадающих селектов
        context["models"] = (
            Artwork.objects.all()
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )
        context["galleries"] = Gallery.objects.all().order_by("name")

        # Умная пагинация с многоточиями
        page_obj = context.get("page_obj")
        if page_obj:
            context["elided_page_range"] = page_obj.paginator.get_elided_page_range(
                number=page_obj.number,
                on_each_side=1,
                on_ends=1,
            )

        # Текущие значения фильтров для формы, бейджей и пагинации
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_model"] = self.request.GET.get("model", "").strip()
        context["current_gallery"] = self.request.GET.get("gallery", "").strip()
        context["current_show"] = self.request.GET.get("show", "").strip()
        context["current_period"] = self.request.GET.get("period", "").strip()
        context["current_rating"] = self.request.GET.get("rating", "").strip()
        context["current_aspect"] = self.request.GET.get("aspect", "").strip()
        context["has_active_filters"] = any(
            [
                context["current_q"],
                context["current_model"],
                context["current_gallery"],
                context["current_show"],
                context["current_period"],
                context["current_rating"],
                context["current_aspect"],
            ]
        )

        return context

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        artwork_ids = request.POST.getlist("artwork_ids")

        if not artwork_ids:
            return redirect(request.get_full_path())
        artworks_qs = Artwork.objects.filter(pk__in=artwork_ids)

        if action == "delete":
            deleted_count, _ = artworks_qs.delete()
            messages.success(
                request,
                f"Удалено артов: {deleted_count}. Место на диске освобождено.",
            )

        elif action in ("add_to_gallery", "remove_from_gallery"):
            gallery_id = request.POST.get("gallery_id")
            if not gallery_id:
                messages.warning(request, "Сначала выберите галерею.")
                return redirect(request.get_full_path())

            gallery = get_object_or_404(Gallery, pk=gallery_id)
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

                cover_id = request.POST.get("cover_id")
                if cover_id and cover_id.isdigit() and int(cover_id) in valid_ids:
                    cover_artwork = Artwork.objects.filter(pk=int(cover_id)).first()
                    if cover_artwork:
                        gallery.cover = cover_artwork
                        gallery.save(update_fields=["cover"])

                messages.success(
                    request,
                    f"В галерею «{gallery.name}» добавлено артов: {len(valid_ids)}.",
                )

        elif action == "set_cover":
            gallery_id = request.POST.get("gallery_id")
            if not gallery_id:
                messages.warning(request, "Сначала выберите галерею.")
                return redirect(request.get_full_path())

            if len(artwork_ids) != 1:
                messages.warning(request, "Для обложки нужно выбрать ровно один арт.")
                return redirect(request.get_full_path())

            gallery = get_object_or_404(Gallery, pk=gallery_id)
            artwork = get_object_or_404(Artwork, pk=artwork_ids[0])
            gallery.cover = artwork
            gallery.save(update_fields=["cover"])
            messages.success(
                request, f"Обложка для галереи «{gallery.name}» обновлена."
            )

        elif action == "update_status":
            bulk_status = request.POST.get("bulk_status", "").strip()
            if not bulk_status:
                messages.warning(request, "Сначала выберите статус.")
                return redirect(request.get_full_path())

            if bulk_status == "hide":
                updated_count = artworks_qs.update(is_hidden=True)
                messages.success(request, f"Скрыто из ленты артов: {updated_count}.")
            elif bulk_status == "unhide":
                updated_count = artworks_qs.update(is_hidden=False)
                messages.success(request, f"Возвращено в ленту артов: {updated_count}.")
            elif bulk_status == "mature":
                updated_count = artworks_qs.update(is_mature=True)
                messages.success(
                    request, f"Метка 18+ установлена для артов: {updated_count}."
                )
            elif bulk_status == "unmature":
                updated_count = artworks_qs.update(is_mature=False)
                messages.success(request, f"Метка 18+ снята с артов: {updated_count}.")

        elif action == "mix_prompts":
            valid_ids = list(artworks_qs.values_list("id", flat=True))[:5]
            if len(valid_ids) < 2:
                messages.warning(request, "Для микса нужно выбрать от 2 до 5 артов.")
                return redirect(request.get_full_path())

            ids_str = ",".join(map(str, valid_ids))
            return redirect(f"{reverse('library:note_create')}?from_arts={ids_str}")

        return redirect(request.get_full_path())


class BatchUploadView(View):
    raise_exception = True

    def post(self, request, *args, **kwargs):
        form = BatchUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return JsonResponse({"status": False, "errors": form.errors}, status=400)
        uploaded_file = form.cleaned_data["file"]

        try:
            data = ArtworkImportService.process_and_save(uploaded_file)
            artwork = Artwork.objects.create(**data)

            return JsonResponse({"status": True, "hash": artwork.hash})
        except Exception as e:
            logger.exception("Error processing uploaded artwork")
            return JsonResponse({"status": False, "error": str(e)}, status=500)


class DetailView(generic.DetailView):
    model = Artwork
    template_name = "library/artwork/detail.html"
    context_object_name = "artwork"
    object: Artwork
    slug_field = "hash"
    slug_url_kwarg = "hash"

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()  # type: ignore

        prompts = (
            f"{self.object.positive_prompt or ''} {self.object.negative_prompt or ''}"
        )
        max_roll = 10 if django_settings.DEBUG else 100_000
        if TEA_COFFEE_RE.search(prompts) and random.randint(1, max_roll) == 1:
            return render(request, "418.html", status=418)

        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)

    def get_queryset(self):
        return Artwork.objects.prefetch_related("galleries")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["settings"] = Settings.load()
        current_artwork = self.object
        context["title"] = f"Artwork {current_artwork.hash[:10]}"

        # Соседние арты
        context["prev_artwork"] = (
            Artwork.objects.filter(uploaded_at__gt=current_artwork.uploaded_at)
            .order_by("uploaded_at")
            .only("hash")
            .first()
        )
        context["next_artwork"] = (
            Artwork.objects.filter(uploaded_at__lt=current_artwork.uploaded_at)
            .order_by("-uploaded_at")
            .only("hash")
            .first()
        )

        return context


class UpdateView(generic.UpdateView):
    model = Artwork
    form_class = ArtworkUpdateForm
    template_name = "library/artwork/edit.html"
    context_object_name = "artwork"
    object: Artwork

    def get_object(self, queryset=None):
        artwork = get_object_or_404(Artwork, hash=self.kwargs.get("hash"))
        return artwork

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактирование арта"
        return context

    def form_valid(self, form):
        messages.success(self.request, "Метаданные арта обновлены")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("library:artwork_detail", kwargs={"hash": self.object.hash})


class DeleteView(generic.DeleteView):
    model = Artwork
    success_url = reverse_lazy("library:index")

    def get_object(self, queryset=None):
        artwork = get_object_or_404(Artwork, hash=self.kwargs.get("hash"))
        return artwork

    def post(self, request, *args, **kwargs):
        messages.success(self.request, "Арт удален, место на диске освобождено")
        return super().post(request, *args, **kwargs)
