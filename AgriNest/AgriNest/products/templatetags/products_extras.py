# AgriNest/products/products_extras.py
from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Template filter to safely get an item from a dictionary using a key.
    Usage: {{ my_dict|get_item:some_key }}
    """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None
