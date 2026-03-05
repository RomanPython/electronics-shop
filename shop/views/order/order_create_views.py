from django.shortcuts import render, redirect
from shop.forms import OrderCreateForm
from shop.models import OrderItem, Product

def order_create(request):
    cart = request.session.get("cart", {})
    if not cart:
        return redirect('shop:cart_detail')

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            for prod_id, qty in cart.items():
                product = Product.objects.get(id=prod_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=product.price,
                    quantity=qty
                )
                product.stock -= int(qty)
                if product.stock <= 0:
                    product.stock = 0
                    product.available = False
                product.save()
            request.session["cart"] = {}
            return render(request, "shop/order/order_created.html", {"order": order})
    else:
        if request.user.is_authenticated:
            initial = {
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "email": request.user.email,
            }
            form = OrderCreateForm(initial=initial)
        else:
            form = OrderCreateForm()

    products = Product.objects.filter(id__in=cart.keys())
    cart_items = [(product, cart[str(product.id)]) for product in products]
    return render(request, "shop/order/order_create.html", {
        "form": form,
        "cart_items": cart_items,
    })
