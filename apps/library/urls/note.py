from django.urls import path

from ..views.note import ListView, CreateView, UpdateView, DeleteView

urlpatterns = [
    path(route="", view=ListView.as_view(), name="note_list"),
    path(route="create/", view=CreateView.as_view(), name="note_create"),
    path(route="<int:pk>/edit/", view=UpdateView.as_view(), name="note_edit"),
    path(route="<int:pk>/delete/", view=DeleteView.as_view(), name="note_delete"),
]
