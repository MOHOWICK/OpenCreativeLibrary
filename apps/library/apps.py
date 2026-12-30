from django.apps import AppConfig


class LibraryConfig(AppConfig):
    name = "apps.library"
    verbose_name = "Библиотека"

    def ready(self):
        import apps.library.signals
