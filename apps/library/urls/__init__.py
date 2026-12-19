from django.urls import include, path

app_name = "library"

urlpatterns = [
    path("artwork/", include("apps.library.urls.artwork")),
    path("gallery/", include("apps.library.urls.gallery")),
    path("note/", include("apps.library.urls.note")),
]
