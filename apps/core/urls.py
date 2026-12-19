from django.urls import path

from .views import (
    OverviewView,
    SettingsUpdateView,
    AboutView,
    DownloadDatabaseBackupView,
)

urlpatterns = [
    path("", OverviewView.as_view(), name="index"),
    path("settings/", SettingsUpdateView.as_view(), name="settings"),
    path(
        "settings/backup/",
        DownloadDatabaseBackupView.as_view(),
        name="download_db_backup",
    ),
    path("about/", AboutView.as_view(), name="about"),
]
