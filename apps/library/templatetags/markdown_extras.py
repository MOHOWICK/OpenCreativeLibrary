import re
import markdown
from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(name="markdown")
def markdown_format(text):
    if not text:
        return ""
    html = markdown.markdown(
        text,
        extensions=[
            "markdown.extensions.fenced_code",
            "markdown.extensions.tables",
            "markdown.extensions.nl2br",
        ],
    )
    return mark_safe(html)


@register.filter(name="markdown_plain")
def markdown_plain(text):
    if not text:
        return ""
    html = markdown.markdown(
        text,
        extensions=[
            "markdown.extensions.fenced_code",
            "markdown.extensions.tables",
        ],
    )
    html = re.sub(r"</(p|h[1-6]|li|tr|blockquote|pre)>", " • ", html)
    html = re.sub(r"</(td|th)>", " ", html)
    plain = strip_tags(html)
    plain = re.sub(r"\s+", " ", plain).strip(" •")
    return plain
