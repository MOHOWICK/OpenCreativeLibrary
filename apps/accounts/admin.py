from django.contrib import admin
from django.contrib.auth.models import Group as BaseGroup
from django.contrib.auth.admin import UserAdmin, GroupAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, Group

admin.site.unregister(BaseGroup)


@admin.register(Group)
class CustomGroupAdmin(GroupAdmin):
    pass


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = (
        *(UserAdmin.fieldsets or ()),
        (
            _("OpenCreativeLibrary Settings"),
            {
                "classes": ("collapse",),
                "fields": (
                    "ignored_positive_tags",
                    "ignored_negative_tags",
                    "similar_stop_tags",
                ),
            },
        ),
    )
