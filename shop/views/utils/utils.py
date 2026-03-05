# shop/utils.py
from shop.models import Product

def ensure_cart_dict(cart):
    return cart if isinstance(cart, dict) else {}


def get_cart_context(request):
    cart = ensure_cart_dict(request.session.get('cart', {}))
    total_items, total_sum = 0, 0
    if cart:
        products_in_cart = Product.objects.filter(id__in=cart.keys())
        total_items = sum(cart.values())
        total_sum = sum(p.price * cart[str(p.id)] for p in products_in_cart)
    return {
        'cart': {
            'total_items': total_items,
            'total_sum': total_sum,
        }
    }
