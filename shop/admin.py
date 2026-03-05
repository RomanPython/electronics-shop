from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .models import (
    Product,
    Smartwatch,
    Category,
    ProductImage,
    CustomUser,
    Subscriber,
    Order,
    OrderItem,
    ColorRef,
    OneClickOrder,
    Favorite,
)
from .resources import (
    ProductResource,
    SmartwatchResource,
    CategoryResource,
    ColorRefResource,
)

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "phone", "email", "is_active", "is_staff", "date_joined"]
    search_fields = ["last_name", "first_name", "phone", "email", "username"]
    readonly_fields = ["date_joined", "last_login"]
    list_filter = ["is_active", "is_staff", "is_superuser"]


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    max_num = 5


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    list_display = ['name', 'brand', 'model', 'category', 'price', 'old_price', 'discount_percent', 'stock', 'available']
    list_filter = ['available', 'brand', 'model', 'category','color']
    search_fields = ['name', 'brand', 'model']
    readonly_fields = ['discount_percent']
    inlines = [ProductImageInline]


@admin.register(Smartwatch)
class SmartwatchAdmin(ImportExportModelAdmin):
    resource_class = SmartwatchResource
    list_display = ['name', 'brand', 'dial_size', 'color', 'price', 'old_price', 'discount_percent', 'stock', 'available']
    list_filter = ['available', 'brand', 'dial_size', 'color']
    search_fields = ['name', 'brand']
    readonly_fields = ['discount_percent']


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    resource_class = CategoryResource
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'image']


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "created_at")
    search_fields = ("email",)
    ordering = ("-created_at",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'first_name', 'last_name', 'email', 'city',
        'created', 'paid', 'delivery_method', 'payment_method', 'comment'
    ]
    list_filter = ['paid', 'created', 'updated']
    search_fields = ['first_name', 'last_name', 'email', 'address', 'comment']
    inlines = [OrderItemInline]
    readonly_fields = ['created', 'updated']
    fields = [
        'user', 'first_name', 'last_name', 'email', 'address', 'postal_code', 'city',
        'delivery_method', 'payment_method', 'comment', 'created', 'updated', 'paid'
    ]

    def delete_model(self, request, obj:Order):
        if not obj.paid:
            for item in obj.items.all():
                if item.product:
                    item.product.stock += item.quantity
                    item.product.save()
        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        for order in queryset:
            if not order.paid:
                for item in order.items.all():
                    if item.product:
                        item.product.stock += item.quantity
                        item.product.save()
        super().delete_queryset(request, queryset)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product', 'price', 'quantity']
    search_fields = ['order__id', 'product__name']


# --- Справочник цветов ---
@admin.register(ColorRef)
class ColorRefAdmin(ImportExportModelAdmin):
    resource_class = ColorRefResource
    list_display = ['name', 'hex_code']
    search_fields = ['name']


# --- Быстрые заказы ---
@admin.register(OneClickOrder)
class OneClickOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'phone', 'name', 'created', 'processed')
    list_filter = ('processed', 'created')
    search_fields = ('phone', 'name', 'product__name')


# --- Избранное ---
@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created')
    search_fields = ('user__username', 'user__email', 'product__name')
    list_filter = ('created',)
    readonly_fields = ('created',)
    ordering = ('-created',)
