from django.contrib import admin
from django.contrib.auth.models import Group as BaseGroup
from django.contrib.auth.admin import GroupAdmin, UserAdmin

from .models import Group, User

admin.site.unregister(BaseGroup)


@admin.register(Group)
class CustomGroupAdmin(GroupAdmin):
    pass


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "show_mature", "is_staff", "last_login")
    list_filter = ("show_mature", "is_staff", "is_active")

    fieldsets = (
        *(UserAdmin.fieldsets or ()),
        (
            "Настройки библиотеки",
            {
                "fields": (
                    "show_mature",
                    "mature_tags",
                    "ignored_positive_tags",
                    "ignored_negative_tags",
                )
            },
        ),
    )
