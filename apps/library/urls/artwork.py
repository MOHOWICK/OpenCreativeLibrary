from django.urls import path
from ..views.artwork import (
    ListView,
    BatchUploadView,
)

urlpatterns = [
    path(route="", view=ListView.as_view(), name="artwork_list"),
    path(route="upload/", view=BatchUploadView.as_view(), name="artwork_upload"),
]
