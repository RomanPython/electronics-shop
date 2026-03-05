from django.shortcuts import render
from shop.models import Product

def viewed_list(request):
    viewed_ids = request.session.get('viewed_products', [])[:15]
    viewed_products = Product.objects.filter(id__in=viewed_ids)
    viewed_products_sorted = sorted(viewed_products, key=lambda p: viewed_ids.index(p.id)) if viewed_ids else []
    return render(request, 'shop/viewed_list.html', {
        'viewed_products': viewed_products_sorted,
    })

