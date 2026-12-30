from django.contrib import admin
from django.urls import reverse
from django.http import HttpResponseRedirect
from .models import Settings


@admin.register(Settings)
class SiteSettingsAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = Settings.load()
        info = (self.model._meta.app_label, self.model._meta.model_name)
        url = reverse("admin:%s_%s_change" % info, args=[obj.pk])
        return HttpResponseRedirect(url)
