from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from shop.models import Product, Favorite

@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('product').order_by('-created')
    favorite_products = [fav.product for fav in favorites]
    return render(request, 'shop/favorites_list.html', {'favorite_products': favorite_products})

@require_POST
@login_required
def toggle_favorite(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)

    if not created:
        favorite.delete()
        is_favorite = False
    else:
        is_favorite = True

    favorites_count = Favorite.objects.filter(user=request.user).count()

    return JsonResponse({
        'is_favorite': is_favorite,
        'favorites_count': favorites_count
    })


@login_required
def clear_favorites(request):
    if request.method == 'POST':
        Favorite.objects.filter(user=request.user).delete()
    return redirect('shop:favorites_list')
