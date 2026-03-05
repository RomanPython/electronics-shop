from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.urls import reverse
from shop.models import Product
from ..utils.utils import ensure_cart_dict, get_cart_context
from django.contrib import messages


@login_required
def add_to_cart(request, product_id):
    cart = ensure_cart_dict(request.session.get('cart', {}))
    product = get_object_or_404(Product, id=product_id)
    cart_quantity = cart.get(str(product_id), 0)

    if cart_quantity + 1 > product.stock:
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({
                "success": False,
                "message": "На складе нет такого количества товара"
            })
        messages.error(request, f'На складе нет такого количества товара для "{product.name}"!')
        return redirect(request.META.get("HTTP_REFERER", "shop:cart_detail"))

    cart[str(product_id)] = cart_quantity + 1
    request.session['cart'] = cart

    products = Product.objects.filter(id__in=cart.keys())
    total_items = sum(cart.values())
    total_sum = sum(p.price * cart[str(p.id)] for p in products)

    if not request.headers.get("x-requested-with") == "XMLHttpRequest":
        messages.success(request, f'Товар "{product.name}" добавлен в корзину!')

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "cart_total_items": total_items,
            "cart_total_sum": int(total_sum),
            "message": f'Товар "{product.name}" добавлен в корзину!'
        })

    return redirect(request.META.get("HTTP_REFERER", "shop:cart_detail"))


@login_required
def cart_detail(request):
    cart = ensure_cart_dict(request.session.get('cart', {}))
    products = Product.objects.filter(id__in=cart.keys())
    total = sum(product.price * cart[str(product.id)] for product in products)

    catalog_url = reverse('shop:catalog')

    cart_info = get_cart_context(request)

    context = {
        "products": products,
        "cart": cart,
        "cart_info": cart_info["cart"],  # totals для навбара
        "total": int(total),
        "catalog_url": catalog_url,
    }
    return render(request, "shop/cart/detail.html", context)


@login_required  # Убрали login_url
def update_cart(request, product_id):
    cart = ensure_cart_dict(request.session.get("cart", {}))
    quantity = int(request.POST.get("quantity", 1))
    product = get_object_or_404(Product, id=product_id)
    products = Product.objects.filter(id__in=cart.keys())
    total_items = sum(cart.values())
    total_sum = sum(p.price * cart[str(p.id)] for p in products)
    item_total = 0

    if str(product_id) in cart:
        item_total = float(product.price * cart[str(product_id)])

    if quantity > product.stock:
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({
                "success": False,
                "message": "На складе нет такого количества товара",
                "cart_total_items": total_items,
                "cart_total_sum": int(total_sum),
                "item_total": int(item_total)
            })
        messages.error(request, f'На складе нет такого количества товара для "{product.name}"!')
        return redirect("shop:cart_detail")

    if quantity > 0:
        cart[str(product_id)] = quantity
    else:
        cart.pop(str(product_id), None)
    request.session["cart"] = cart

    products = Product.objects.filter(id__in=cart.keys())
    total_items = sum(cart.values())
    total_sum = sum(p.price * cart[str(p.id)] for p in products)

    item_total = 0
    if str(product_id) in cart:
        item_total = float(product.price * cart[str(product_id)])

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "cart_total_items": total_items,
            "cart_total_sum": int(total_sum),
            "item_total": int(item_total)
        })

    return redirect("shop:cart_detail")


@login_required  #
def remove_from_cart(request, product_id):
    cart = ensure_cart_dict(request.session.get("cart", {}))
    cart.pop(str(product_id), None)
    request.session["cart"] = cart

    products = Product.objects.filter(id__in=cart.keys())
    total_items = sum(cart.values())
    total_sum = sum(p.price * cart[str(p.id)] for p in products)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "cart_total_items": total_items,
            "cart_total_sum": int(total_sum)  #   убираем копейки
        })
    return redirect("shop:cart_detail")


@login_required
def clear_cart(request):
    request.session["cart"] = {}
    return redirect("shop:catalog")
