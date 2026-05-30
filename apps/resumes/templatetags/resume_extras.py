"""
templatetags/resume_extras.py
──────────────────────────────
Custom template filters for the resume app.

Usage in templates:
    {% load resume_extras %}
    {{ my_dict|get_item:"some_key" }}
"""
from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Return dictionary[key], or None if missing.

    Example:
        {{ all_themes|get_item:theme_key }}
    """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None