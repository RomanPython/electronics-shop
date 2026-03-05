from shop.models import Product, Favorite

def cart_info(request):
    # --- Корзина ---
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())
    cart_total = sum(product.price * int(cart.get(str(product.id), 0)) for product in products)
    cart_item_count = sum(int(cart.get(str(product.id), 0)) for product in products)

    # --- Просмотренные  ---
    viewed_ids = request.session.get('viewed_products', [])[:12]
    viewed_products = Product.objects.filter(id__in=viewed_ids)
    viewed_products_sorted = sorted(viewed_products, key=lambda p: viewed_ids.index(p.id)) if viewed_ids else []

    # --- Избранное ---
    user_favorites = []
    if request.user.is_authenticated:
        user_favorites = list(Favorite.objects.filter(user=request.user).values_list('product_id', flat=True))


    return {
        'cart_total': cart_total,
        'cart_item_count': cart_item_count,
        'viewed_products': viewed_products_sorted,  # Список просмотренных товаров (объекты)
        'viewed_count': len(viewed_products_sorted), # Счётчик
        'favorites_count': len(user_favorites),          # Счётчик избранного
        'user_favorites': user_favorites,         # Список ID избранных товаров
    }
