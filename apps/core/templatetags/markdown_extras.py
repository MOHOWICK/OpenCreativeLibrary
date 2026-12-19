import re
import markdown
import xml.etree.ElementTree as etree
from django import template
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

register = template.Library()


class PromptTagInlineProcessor(InlineProcessor):
    def handleMatch(self, m, data):
        tag_text = m.group(1)

        el = etree.Element("span")
        el.set(
            "class",
            "prompt-tag badge bg-info-subtle border border-info-subtle text-info-emphasis rounded-pill text-wrap text-start",
        )
        el.text = tag_text

        return el, m.start(0), m.end(0)


class PromptTagExtension(Extension):
    def extendMarkdown(self, md):
        md.inlinePatterns.register(
            PromptTagInlineProcessor(r"\[\[(.*?)\]\]", md),
            "prompt_tag",
            175,
        )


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
            PromptTagExtension(),
        ],
    )
    return mark_safe(html)


@register.filter(name="markdown_plain")
def markdown_plain(text):
    if not text:
        return ""
    clean_text = re.sub(r"\[\[(.*?)\]\]", r"\1", text)
    html = markdown.markdown(
        clean_text,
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
