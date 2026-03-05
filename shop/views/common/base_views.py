from django.shortcuts import render
from shop.models import Product

def home(request):
    latest_products = Product.objects.filter(available=True).order_by('-created')[:20]
    sale_products = Product.objects.filter(
        available=True,
        old_price__gt=0
    ).order_by('-created')[:20]
    context = {
        "latest_products": latest_products,
        "sale_products": sale_products,
    }
    return render(request, 'shop/home.html', context)

