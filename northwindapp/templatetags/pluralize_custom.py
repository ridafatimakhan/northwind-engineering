from django import template

register = template.Library()

@register.filter
def pluralize_custom(value, arg="s"):
    """
    Returns the arg if value is not 1, otherwise returns an empty string.
    """
    try:
        if int(value) != 1:
            return arg
    except ValueError:
        pass
    return ""
