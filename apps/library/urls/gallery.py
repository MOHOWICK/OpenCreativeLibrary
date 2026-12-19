from django.urls import path

from ..views.gallery import ListView, CreateView, UpdateView, DeleteView

urlpatterns = [
    path(route="", view=ListView.as_view(), name="gallery_list"),
    path(route="create/", view=CreateView.as_view(), name="gallery_create"),
    path(route="<int:pk>/edit/", view=UpdateView.as_view(), name="gallery_edit"),
    path(route="<int:pk>/delete/", view=DeleteView.as_view(), name="gallery_delete"),
]
