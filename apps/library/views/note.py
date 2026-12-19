import logging
from django.contrib import messages
from django.db.models import Q
from django.urls import reverse_lazy
from django.views import generic

from ..models import Note, Artwork
from ..forms import NoteForm
from ..services import PromptMixerService

logger = logging.getLogger(__name__)


class ListView(generic.ListView):
    model = Note
    template_name = "library/note/list.html"
    context_object_name = "notes"
    paginate_by = 20

    def get_queryset(self):
        qs = Note.objects.all()

        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(content__icontains=q)
                | Q(positive_prompt__icontains=q)
                | Q(model_name__icontains=q)
            )

        category = self.request.GET.get("category", "").strip()
        if category:
            qs = qs.filter(category=category)

        model_name = self.request.GET.get("model", "").strip()
        if model_name:
            qs = qs.filter(model_name=model_name)

        show = self.request.GET.get("show", "").strip()
        if show == "hidden":
            qs = qs.filter(is_hidden=True)
        elif show == "all":
            pass
        else:
            qs = qs.filter(is_hidden=False)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Заметки"
        context["categories"] = Note.Category.choices

        context["available_models"] = (
            Note.objects.all()
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )

        # Текущие значения фильтров для формы, бейджей и пагинации
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_model"] = self.request.GET.get("model", "").strip()
        context["current_category"] = self.request.GET.get("category", "").strip()
        context["current_show"] = self.request.GET.get("show", "").strip()

        context["has_active_filters"] = any(
            [
                context["current_q"],
                context["current_model"],
                context["current_category"],
                context["current_show"],
            ]
        )
        return context


class CreateView(generic.CreateView):
    model = Note
    form_class = NoteForm
    template_name = "library/note/create_or_edit.html"
    success_url = reverse_lazy("library:note_list")

    def get_initial(self):
        initial = super().get_initial()
        from_arts = self.request.GET.get("from_arts", "")

        if from_arts:
            art_ids = [int(x) for x in from_arts.split(",") if x.isdigit()][:5]
            if len(art_ids) >= 2:
                arts = Artwork.objects.filter(pk__in=art_ids)
                initial.update(PromptMixerService.build_mix_initial_data(arts))

        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Новая заметка"
        context["model_suggestions"] = (
            Artwork.objects.all()
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .order_by("model_name")
            .distinct()
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Заметка создана")
        return super().form_valid(form)


class UpdateView(generic.UpdateView):
    model = Note
    form_class = NoteForm
    template_name = "library/note/create_or_edit.html"
    success_url = reverse_lazy("library:note_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактирование заметки"
        context["model_suggestions"] = (
            Artwork.objects.all()
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .order_by("model_name")
            .distinct()
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "Заметка обновленна")
        return super().form_valid(form)


class DeleteView(generic.DeleteView):
    model = Note
    success_url = reverse_lazy("library:note_list")

    def post(self, request, *args, **kwargs):
        messages.success(self.request, "Заметка удалена")
        return super().post(request, *args, **kwargs)
