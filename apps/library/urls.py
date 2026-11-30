from django.urls import path

from .views import artwork, gallery, note

app_name = "library"

# Арты
urlpatterns = [
    path(
        route="",
        view=artwork.IndexView.as_view(),
        name="index",
    ),
    path(
        route="artwork/upload/",
        view=artwork.ArtworkBatchUploadView.as_view(),
        name="artwork_upload",
    ),
    path(
        route="artwork/<str:hash>/",
        view=artwork.ArtworkDetailView.as_view(),
        name="artwork_detail",
    ),
    path(
        route="art/<str:hash>/edit/",
        view=artwork.ArtworkUpdateView.as_view(),
        name="artwork_edit",
    ),
    path(
        route="art/<str:hash>/delete/",
        view=artwork.ArtworkDeleteView.as_view(),
        name="artwork_delete",
    ),
]

# Галереи
urlpatterns += [
    path(
        route="galleries/",
        view=gallery.GalleryListView.as_view(),
        name="gallery_list",
    ),
    path(
        route="galleries/create/",
        view=gallery.GalleryCreateView.as_view(),
        name="gallery_create",
    ),
    path(
        route="galleries/<int:pk>/edit/",
        view=gallery.GalleryUpdateView.as_view(),
        name="gallery_edit",
    ),
    path(
        route="galleries/<int:pk>/delete/",
        view=gallery.GalleryDeleteView.as_view(),
        name="gallery_delete",
    ),
]

# Заметки
urlpatterns += [
    path(
        route="notes/",
        view=note.NoteListView.as_view(),
        name="note_list",
    ),
    path(
        route="notes/create/",
        view=note.NoteCreateView.as_view(),
        name="note_create",
    ),
    path(
        route="notes/<int:pk>/edit/",
        view=note.NoteUpdateView.as_view(),
        name="note_edit",
    ),
    path(
        route="notes/<int:pk>/delete/",
        view=note.NoteDeleteView.as_view(),
        name="note_delete",
    ),
]
