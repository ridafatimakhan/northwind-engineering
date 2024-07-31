# northwindapp/templatetags/custom_filters.py

from django import template
import os

register = template.Library()

@register.filter
def basename(value):
    """Returns the base name of the file."""
    return os.path.basename(value)

