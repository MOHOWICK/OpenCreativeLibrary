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
    list_display = (
        "username",
        "mature_filter_mode",
        "items_per_page",
        "is_staff",
        "last_login",
    )
    list_filter = ("mature_filter_mode", "is_staff", "is_active")

    fieldsets = (
        *(UserAdmin.fieldsets or ()),
        (
            "Настройки библиотеки",
            {
                "fields": (
                    "mature_filter_mode",
                    "items_per_page",
                )
            },
        ),
    )
