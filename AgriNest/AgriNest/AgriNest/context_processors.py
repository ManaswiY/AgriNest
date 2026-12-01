# AgriNest/context_processors.py

def cart_count(request):
    """
    Makes 'cart_item_count' available in all templates.
    Returns total quantity of items in the user's session cart.
    """
    from products.views import _get_cart  # Reuse the cart helper

    try:
        cart = _get_cart(request.session)
        total_items = sum(item['quantity'] for item in cart.values()) if cart else 0
    except Exception:
        total_items = 0
    return {'cart_item_count': total_items}
