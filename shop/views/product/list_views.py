from django.shortcuts import render, get_object_or_404
from django.db.models import Min, Max, Q, Avg, F, ExpressionWrapper, FloatField
from django.db.models.functions import Lower
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from shop.models import Category, Product, Smartwatch
from ..utils.utils import get_cart_context


def product_list(request, category_slug=None):
    sort_by = request.GET.get('sort')
    on_sale = request.GET.get('on_sale')
    in_stock = request.GET.get('in_stock')
    categories = Category.objects.all()
    category = None
    filters_type = None
    query = request.GET.get('q')

    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    selected_brands = request.GET.getlist('brand')
    selected_models = request.GET.getlist('model')
    selected_colors = request.GET.getlist('color')
    selected_storages = request.GET.getlist('storage')
    selected_dial_sizes = request.GET.getlist('dial_size')

    all_models, all_colors, all_storages, all_dial_sizes, brands = [], [], [], [], []
    context = {}

    if query:
        filters_type = "search"
        q = query.lower()
        products = Product.objects.annotate(
            name_l=Lower('name'),
            brand_l=Lower('brand'),
        ).filter(
            Q(name_l__contains=q) | Q(brand_l__contains=q)
        )

    elif category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        cat_name = category.name.lower()

        # --- Смартфоны ---
        if cat_name == "смартфоны":
            filters_type = "smartphone"
            base_qs = Product.objects.filter(category=category)

            # --- Бренды: учитываем ВСЁ кроме брендов ---
            brands_qs = base_qs
            if price_min:
                brands_qs = brands_qs.filter(price__gte=price_min)
            if price_max:
                brands_qs = brands_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                brands_qs = brands_qs.filter(available=True)
            if on_sale == 'true':
                brands_qs = brands_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_models:
                brands_qs = brands_qs.filter(model__in=selected_models)
            if selected_colors:
                brands_qs = brands_qs.filter(color__in=selected_colors)
            if selected_storages:
                brands_qs = brands_qs.filter(storage__in=selected_storages)
            brands = brands_qs.values_list('brand', flat=True).distinct().order_by('brand')

            # --- Модели: учитываем все кроме моделей ---
            models_qs = base_qs
            if price_min:
                models_qs = models_qs.filter(price__gte=price_min)
            if price_max:
                models_qs = models_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                models_qs = models_qs.filter(available=True)
            if on_sale == 'true':
                models_qs = models_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                models_qs = models_qs.filter(brand__in=selected_brands)
            if selected_colors:
                models_qs = models_qs.filter(color__in=selected_colors)
            if selected_storages:
                models_qs = models_qs.filter(storage__in=selected_storages)
            all_models = models_qs.values_list('model', flat=True).distinct().order_by('model')

            # --- Цвета: учитываем все кроме цветов ---
            colors_qs = base_qs
            if price_min:
                colors_qs = colors_qs.filter(price__gte=price_min)
            if price_max:
                colors_qs = colors_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                colors_qs = colors_qs.filter(available=True)
            if on_sale == 'true':
                colors_qs = colors_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                colors_qs = colors_qs.filter(brand__in=selected_brands)
            if selected_models:
                colors_qs = colors_qs.filter(model__in=selected_models)
            if selected_storages:
                colors_qs = colors_qs.filter(storage__in=selected_storages)
            all_colors = colors_qs.values_list('color', flat=True).distinct().order_by('color')

            # --- Память: учитываем все кроме памяти ---
            storages_qs = base_qs
            if price_min:
                storages_qs = storages_qs.filter(price__gte=price_min)
            if price_max:
                storages_qs = storages_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                storages_qs = storages_qs.filter(available=True)
            if on_sale == 'true':
                storages_qs = storages_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                storages_qs = storages_qs.filter(brand__in=selected_brands)
            if selected_models:
                storages_qs = storages_qs.filter(model__in=selected_models)
            if selected_colors:
                storages_qs = storages_qs.filter(color__in=selected_colors)
            all_storages = storages_qs.values_list('storage', flat=True).distinct().order_by('storage')

            # --- Основной  для товаров ---
            products = base_qs
            if selected_brands:
                products = products.filter(brand__in=selected_brands)
            if selected_models:
                products = products.filter(model__in=selected_models)
            if selected_colors:
                products = products.filter(color__in=selected_colors)
            if selected_storages:
                products = products.filter(storage__in=selected_storages)
            if price_min:
                products = products.filter(price__gte=price_min)
            if price_max:
                products = products.filter(price__lte=price_max)
            if in_stock == 'true':
                products = products.filter(available=True)
            if on_sale == 'true':
                products = products.filter(old_price__isnull=False).exclude(old_price=0)

        # --- Наушники ---
        elif cat_name == "наушники":
            filters_type = "headphones"
            base_qs = Product.objects.filter(category=category)

            # --- Бренды ---
            brands_qs = base_qs
            if price_min:
                brands_qs = brands_qs.filter(price__gte=price_min)
            if price_max:
                brands_qs = brands_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                brands_qs = brands_qs.filter(available=True)
            if on_sale == 'true':
                brands_qs = brands_qs.filter(old_price__isnull=False).exclude(old_price=0)
            brands = brands_qs.values_list('brand', flat=True).distinct().order_by('brand')

            products = base_qs
            if selected_brands:
                products = products.filter(brand__in=selected_brands)
            if price_min:
                products = products.filter(price__gte=price_min)
            if price_max:
                products = products.filter(price__lte=price_max)
            if in_stock == 'true':
                products = products.filter(available=True)
            if on_sale == 'true':
                products = products.filter(old_price__isnull=False).exclude(old_price=0)

        # --- Аксессуары ---
        elif cat_name == "аксессуары":
            filters_type = "accessory"
            base_qs = Product.objects.filter(category=category)

            # --- Бренды ---
            brands_qs = base_qs
            if price_min:
                brands_qs = brands_qs.filter(price__gte=price_min)
            if price_max:
                brands_qs = brands_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                brands_qs = brands_qs.filter(available=True)
            if on_sale == 'true':
                brands_qs = brands_qs.filter(old_price__isnull=False).exclude(old_price=0)
            brands = brands_qs.values_list('brand', flat=True).distinct().order_by('brand')

            products = base_qs
            if selected_brands:
                products = products.filter(brand__in=selected_brands)
            if price_min:
                products = products.filter(price__gte=price_min)
            if price_max:
                products = products.filter(price__lte=price_max)
            if in_stock == 'true':
                products = products.filter(available=True)
            if on_sale == 'true':
                products = products.filter(old_price__isnull=False).exclude(old_price=0)

        # --- Умные часы ---
        elif cat_name == "умные часы":
            filters_type = "smartwatch"
            base_qs = Smartwatch.objects.filter(category=category)

            # --- Бренды ---
            brands_qs = base_qs
            if price_min:
                brands_qs = brands_qs.filter(price__gte=price_min)
            if price_max:
                brands_qs = brands_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                brands_qs = brands_qs.filter(available=True)
            if on_sale == 'true':
                brands_qs = brands_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_models:
                brands_qs = brands_qs.filter(model__in=selected_models)
            if selected_colors:
                brands_qs = brands_qs.filter(color__in=selected_colors)
            if selected_dial_sizes:
                brands_qs = brands_qs.filter(dial_size__in=selected_dial_sizes)
            brands = brands_qs.values_list('brand', flat=True).distinct().order_by('brand')

            # --- Модели ---
            models_qs = base_qs
            if price_min:
                models_qs = models_qs.filter(price__gte=price_min)
            if price_max:
                models_qs = models_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                models_qs = models_qs.filter(available=True)
            if on_sale == 'true':
                models_qs = models_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                models_qs = models_qs.filter(brand__in=selected_brands)
            if selected_colors:
                models_qs = models_qs.filter(color__in=selected_colors)
            if selected_dial_sizes:
                models_qs = models_qs.filter(dial_size__in=selected_dial_sizes)
            all_models = models_qs.values_list('model', flat=True).distinct().order_by('model')

            # --- Цвета ---
            colors_qs = base_qs
            if price_min:
                colors_qs = colors_qs.filter(price__gte=price_min)
            if price_max:
                colors_qs = colors_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                colors_qs = colors_qs.filter(available=True)
            if on_sale == 'true':
                colors_qs = colors_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                colors_qs = colors_qs.filter(brand__in=selected_brands)
            if selected_models:
                colors_qs = colors_qs.filter(model__in=selected_models)
            if selected_dial_sizes:
                colors_qs = colors_qs.filter(dial_size__in=selected_dial_sizes)
            all_colors = colors_qs.values_list('color', flat=True).distinct().order_by('color')

            # --- Размер циферблата ---
            dial_sizes_qs = base_qs
            if price_min:
                dial_sizes_qs = dial_sizes_qs.filter(price__gte=price_min)
            if price_max:
                dial_sizes_qs = dial_sizes_qs.filter(price__lte=price_max)
            if in_stock == 'true':
                dial_sizes_qs = dial_sizes_qs.filter(available=True)
            if on_sale == 'true':
                dial_sizes_qs = dial_sizes_qs.filter(old_price__isnull=False).exclude(old_price=0)
            if selected_brands:
                dial_sizes_qs = dial_sizes_qs.filter(brand__in=selected_brands)
            if selected_models:
                dial_sizes_qs = dial_sizes_qs.filter(model__in=selected_models)
            if selected_colors:
                dial_sizes_qs = dial_sizes_qs.filter(color__in=selected_colors)
            all_dial_sizes = dial_sizes_qs.values_list('dial_size', flat=True).distinct().order_by('dial_size')

            products = base_qs
            if selected_brands:
                products = products.filter(brand__in=selected_brands)
            if selected_models:
                products = products.filter(model__in=selected_models)
            if selected_colors:
                products = products.filter(color__in=selected_colors)
            if selected_dial_sizes:
                products = products.filter(dial_size__in=selected_dial_sizes)
            if price_min:
                products = products.filter(price__gte=price_min)
            if price_max:
                products = products.filter(price__lte=price_max)
            if in_stock == 'true':
                products = products.filter(available=True)
            if on_sale == 'true':
                products = products.filter(old_price__isnull=False).exclude(old_price=0)

        else:
            products = Product.objects.filter(category=category)

    else:
        context.update({'categories': categories, 'category': None, 'filters_type': None})
        context.update(get_cart_context(request))
        return render(request, 'shop/product/list.html', context)

    # --- Сортировка ---
    if sort_by == 'name_asc':
        products = products.order_by('name')
    elif sort_by == 'name_desc':
        products = products.order_by('-name')
    elif sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.annotate(
            avg_rating=Avg('reviews__rating')
        ).order_by('-avg_rating', '-views', 'name')
    elif sort_by == 'newest':
        products = products.order_by('-created')
    elif sort_by == 'discount':
        products = products.filter(old_price__isnull=False, old_price__gt=F('price'))
        products = products.annotate(
            calc_discount=ExpressionWrapper(
                (F('old_price') - F('price')) * 100.0 / F('old_price'),
                output_field=FloatField()
            )
        ).order_by('-calc_discount', 'name')
    elif sort_by == 'popularity':
        products = products.order_by('-views', 'name')
    else:
        products = products.order_by('-id')

    # --- Пагинация ---
    paginator = Paginator(products, 16)
    page = request.GET.get('page')
    try:
        products_page = paginator.page(page)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)

    prices = paginator.object_list.aggregate(
        min_price=Min('price'),
        max_price=Max('price')
    )

    context.update({
        'categories': categories,
        'category': category,
        'products': products_page,
        'brands': brands,
        'models': all_models,
        'colors': all_colors,
        'storages': all_storages,
        'dial_sizes': all_dial_sizes,
        'selected_brands': selected_brands,
        'selected_models': selected_models,
        'selected_colors': selected_colors,
        'selected_storages': selected_storages,
        'selected_dial_sizes': selected_dial_sizes,
        'price_min': price_min if price_min else prices.get('min_price', ''),
        'price_max': price_max if price_max else prices.get('max_price', ''),
        'in_stock': in_stock,
        'query': query,
        'filters_type': filters_type,
    })
    context.update(get_cart_context(request))
    return render(request, 'shop/product/list.html', context)