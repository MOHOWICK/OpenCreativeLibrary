from django.urls import include, path

app_name = "library"

urlpatterns = [
    path("artwork/", include("apps.library.urls.artwork")),
]
