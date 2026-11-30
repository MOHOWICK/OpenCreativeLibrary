import logging
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from ..models import Note, Artwork
from ..forms import NoteForm

logger = logging.getLogger(__name__)


class NoteListView(LoginRequiredMixin, ListView):
    model = Note
    template_name = "library/note/list.html"
    context_object_name = "notes"
    paginate_by = 20

    def get_queryset(self):
        qs = Note.objects.filter(user=self.request.user)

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

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Notes")
        context["categories"] = Note.Category.choices
        context["current_q"] = self.request.GET.get("q", "")
        context["current_category"] = self.request.GET.get("category", "")
        context["current_model"] = self.request.GET.get("model", "")
        context["available_models"] = (
            Note.objects.filter(user=self.request.user)
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .distinct()
            .order_by("model_name")
        )
        return context


class NoteCreateView(LoginRequiredMixin, CreateView):
    model = Note
    form_class = NoteForm
    template_name = "library/note/create_or_edit.html"
    success_url = reverse_lazy("library:note_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("New Note")
        context["model_suggestions"] = (
            Artwork.objects.filter(user=self.request.user)
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .order_by("model_name")
            .distinct()
        )
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, _("Note created."))
        return super().form_valid(form)


class NoteUpdateView(LoginRequiredMixin, UpdateView):
    model = Note
    form_class = NoteForm
    template_name = "library/note/create_or_edit.html"
    success_url = reverse_lazy("library:note_list")

    def get_queryset(self):
        return Note.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = _("Edit Note")
        context["model_suggestions"] = (
            Artwork.objects.filter(user=self.request.user)
            .exclude(model_name__isnull=True)
            .exclude(model_name="")
            .values_list("model_name", flat=True)
            .order_by("model_name")
            .distinct()
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, _("Note updated."))
        return super().form_valid(form)


class NoteDeleteView(LoginRequiredMixin, DeleteView):
    model = Note
    success_url = reverse_lazy("library:note_list")

    def get_queryset(self):
        return Note.objects.filter(user=self.request.user)

    def post(self, request, *args, **kwargs):
        messages.success(self.request, _("Note deleted."))
        return super().post(request, *args, **kwargs)
