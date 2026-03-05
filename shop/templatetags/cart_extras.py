from django import template
register = template.Library()

@register.filter
def get_item(dictionary, key):
    if isinstance(dictionary, dict):
        return dictionary.get(str(key), 0)
    return 0

@register.filter
def mul(price, quantity):

    try:
        return float(price) * int(quantity)
    except (ValueError, TypeError):
        return 0


