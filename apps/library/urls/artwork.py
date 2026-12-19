from django.urls import path
from ..views.artwork import (
    ListView,
    BatchUploadView,
    DetailView,
    UpdateView,
    DeleteView,
)

urlpatterns = [
    path(route="", view=ListView.as_view(), name="artwork_list"),
    path(route="upload/", view=BatchUploadView.as_view(), name="artwork_upload"),
    path(route="<str:hash>/", view=DetailView.as_view(), name="artwork_detail"),
    path(route="<str:hash>/edit/", view=UpdateView.as_view(), name="artwork_edit"),
    path(route="<str:hash>/delete/", view=DeleteView.as_view(), name="artwork_delete"),
]
