from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages

from shop.models import Product, Smartwatch, ColorRef, OneClickOrder, Review
from ..utils.utils import get_cart_context
from shop.forms import OneClickOrderForm, ReviewForm


def product_detail(request, id, slug):
    try:
        product = Product.objects.get(id=id, slug=slug)
    except Product.DoesNotExist:
        product = get_object_or_404(Smartwatch, id=id, slug=slug)

    review_form = None
    reviews = product.reviews.select_related('user').all()

    if request.user.is_authenticated:
        # ищем существующий отзыв
        try:
            user_review = Review.objects.get(product=product, user=request.user)
        except Review.DoesNotExist:
            user_review = None

        if request.method == 'POST' and 'review_submit' in request.POST:
            review_form = ReviewForm(request.POST, instance=user_review)
            if review_form.is_valid():
                r = review_form.save(commit=False)
                r.product = product
                r.user = request.user
                r.save()
                messages.success(request, 'Отзыв сохранён.')
                return redirect(product.get_absolute_url())
        else:
            review_form = ReviewForm(instance=user_review)

    main_image = product.image1

    extra_images = []
    for field_name in ['image2', 'image3', 'image4']:
        img = getattr(product, field_name, None)
        if img and getattr(img, 'name', '').strip():
            extra_images.append(img)

    color_variants = []
    color_groups = {}

    if isinstance(product, Smartwatch):
        all_same_model = Smartwatch.objects.filter(
            brand=product.brand,
            model=product.model,
            category=product.category
        )
    else:
        all_same_model = Product.objects.filter(
            brand=product.brand,
            model=product.model,
            category=product.category
        )

    colors_hex = {c.name.lower(): c.hex_code for c in ColorRef.objects.all()}

    seen_colors = set()
    for item in all_same_model:
        if item.color not in seen_colors:
            item.hex_color = colors_hex.get(item.color.lower(), '#dddddd')
            color_variants.append(item)
            seen_colors.add(item.color)

    for item in all_same_model:
        color_groups.setdefault(item.color, []).append(item)

    viewed = request.session.get('viewed_products', [])
    if product.id in viewed:
        viewed.remove(product.id)
    viewed.insert(0, product.id)
    request.session['viewed_products'] = viewed[:12]

    product.views += 1
    product.save(update_fields=['views'])

    context = {
        'product': product,
        'main_image': main_image,
        'images': extra_images,
        'color_variants': color_variants,
        'color_groups': color_groups,
        'reviews': reviews,
        'review_form': review_form,
    }
    context.update(get_cart_context(request))
    return render(request, 'shop/product/detail.html', context)


@require_POST
def clear_viewed_products(request):
    if 'viewed_products' in request.session:
        del request.session['viewed_products']
        request.session.modified = True
    return redirect(request.META.get('HTTP_REFERER', '/'))


@require_POST
def one_click_order(request, product_id):
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        product = get_object_or_404(Smartwatch, id=product_id)

    form = OneClickOrderForm(request.POST)
    if not form.is_valid():
        # Показываем все сообщения об ошибках
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect(product.get_absolute_url())

    phone = form.cleaned_data['phone']
    name = form.cleaned_data.get('name', '')

    OneClickOrder.objects.create(
        product=product,
        phone=phone,
        name=name,
        user=request.user if request.user.is_authenticated else None,
    )

    messages.success(request, 'Заявка принята, в ближайшее время с вами свяжется менеджер.')
    return redirect(product.get_absolute_url())
