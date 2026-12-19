from django import template
from django.utils.formats import date_format
from django.utils.timezone import is_aware, localtime

register = template.Library()


@register.inclusion_tag("partials/_timeago_badge.html")
def timeago_badge(
    obj=None,
    updated_at=None,
    created_at=None,
    created_label="Создано",
    updated_label="Обновлено",
):
    if obj is not None:
        created_at = (
            created_at
            or getattr(obj, "created_at", None)
            or getattr(obj, "uploaded_at", None)
        )
        updated_at = updated_at or getattr(obj, "updated_at", None) or created_at

    if not updated_at:
        return {"updated_at": None}

    local_updated = localtime(updated_at) if is_aware(updated_at) else updated_at
    local_created = (
        (localtime(created_at) if is_aware(created_at) else created_at)
        if created_at
        else None
    )

    fmt = "d.m.Y H:i"
    updated_str = date_format(local_updated, fmt)
    created_str = date_format(local_created, fmt) if local_created else None

    if created_str and created_str != updated_str:
        tooltip = f"{created_label}: {created_str}<br>{updated_label}: {updated_str}"
        is_html = True
    elif created_str:
        tooltip = f"{created_label}: {created_str}"
        is_html = False
    else:
        tooltip = updated_str
        is_html = False

    return {
        "updated_at": updated_at,
        "tooltip": tooltip,
        "is_html": is_html,
    }
