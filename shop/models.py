from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db.models import Avg, Count

class CustomUser(AbstractUser):
    first_name = models.CharField('Имя', max_length=50)
    last_name = models.CharField('Фамилия', max_length=50)
    phone = models.CharField('Мобильный телефон', max_length=20, unique=True)
    email = models.EmailField('E-mail', unique=True)

    def __str__(self):
        return f'{self.last_name} {self.first_name}' or self.username

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'


def product_image_path(instance, filename):
    return filename

def product_gallery_path(instance, filename):
    return filename

class Category(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name='Название категории')
    slug = models.SlugField(max_length=200, unique=True, db_index=True, verbose_name='URL категории')
    image = models.ImageField(upload_to='category_images/', blank=True, null=True, verbose_name='Изображение категории')

    class Meta:
        ordering = ('name',)
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:product_list_by_category', args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE, verbose_name='Категория')
    brand = models.CharField(max_length=100, verbose_name='Бренд', default='Unknown')
    model = models.CharField(max_length=100, verbose_name='Модель', default='Unknown')
    name = models.CharField(max_length=200, db_index=True, verbose_name='Название товара')
    slug = models.SlugField(max_length=200, db_index=True, verbose_name='URL товара')
    color = models.CharField(max_length=50, verbose_name='Цвет')
    storage = models.CharField(max_length=50, verbose_name='Память', blank=True, default="")
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    old_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name='Старая цена')
    stock = models.PositiveIntegerField(verbose_name='Остаток на складе')
    available = models.BooleanField(default=True, verbose_name='В наличии')

    image1 = models.ImageField(upload_to=product_image_path, blank=True, null=True, verbose_name='Изображение 1 (основное)')
    image2 = models.ImageField(upload_to=product_image_path, blank=True, null=True, verbose_name='Изображение 2')
    image3 = models.ImageField(upload_to=product_image_path, blank=True, null=True, verbose_name='Изображение 3')
    image4 = models.ImageField(upload_to=product_image_path, blank=True, null=True, verbose_name='Изображение 4')

    views = models.PositiveIntegerField(default=0, verbose_name='Количество просмотров')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        ordering = ('-created',)
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return self.name

    @property
    def image(self):
        return self.image1

    def get_absolute_url(self):
        return reverse('shop:product_detail', args=[self.id, self.slug])

    def save(self, *args, **kwargs):
        self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(round((self.old_price - self.price) / self.old_price * 100))
        return 0

    @property
    def rating_avg(self):
        return self.reviews.aggregate(v=Avg('rating'))['v'] or 0

    @property
    def rating_count(self):
        return self.reviews.aggregate(c=Count('id'))['c'] or 0


class Smartwatch(Product):
    dial_size = models.CharField(max_length=50, verbose_name='Размер циферблата')

    class Meta:
        verbose_name = 'Умные часы'
        verbose_name_plural = 'Умные часы'

    def save(self, *args, **kwargs):
        base_slug = slugify(self.name)
        self.slug = f"{base_slug}-{slugify(self.dial_size)}-{slugify(self.color)}"
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey('Product', related_name='images', on_delete=models.CASCADE, verbose_name='Товар')
    image = models.ImageField(upload_to=product_gallery_path, verbose_name='Дополнительное изображение')

    class Meta:
        verbose_name = 'Изображение товара'
        verbose_name_plural = 'Изображения товаров'

    def __str__(self):
        return f"Изображение для {self.product.name}"


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


# --- отзывы ---
class Review(models.Model):
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE, verbose_name='Товар')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='reviews', on_delete=models.CASCADE, verbose_name='Пользователь')
    rating = models.PositiveSmallIntegerField('Оценка', default=5)
    text = models.TextField('Отзыв', blank=True)
    created_at = models.DateTimeField('Дата отзыва', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['product', 'user'], name='unique_review_per_user_product')
        ]

    def __str__(self):
        return f'Отзыв {self.rating}★ для {self.product} от {self.user}'


# --- Избранное ---
class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites', verbose_name='Пользователь')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorited_by', verbose_name='Товар')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        unique_together = ('user', 'product')
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        ordering = ('-created',)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


# --- Оформление заказов ---
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Пользователь')
    first_name = models.CharField(max_length=250, verbose_name='Имя')
    last_name = models.CharField(max_length=250, verbose_name='Фамилия')
    email = models.EmailField(verbose_name='E-mail')
    address = models.CharField(max_length=250, verbose_name='Адрес', blank=True)
    postal_code = models.CharField(max_length=20, verbose_name='Индекс', blank=True)
    city = models.CharField(max_length=100, verbose_name='Город', blank=True)

    DELIVERY_CHOICES = (
        ('pickup', 'Самовывоз'),
        ('courier', 'Курьер'),
    )
    PAYMENT_CHOICES = (
        ('cash', 'Наличные'),
        ('card', 'Карта'),
    )
    delivery_method = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default='pickup', verbose_name='Способ получения')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cash', verbose_name='Способ оплаты')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated = models.DateTimeField(auto_now=True, verbose_name='Обновлено')
    paid = models.BooleanField(default=False, verbose_name='Оплачен')
    comment = models.TextField(blank=True, verbose_name="Комментарий к заказу")

    class Meta:
        ordering = ('-created',)
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'

    def get_total_cost(self):
        return sum(item.price * item.quantity for item in self.items.all())

    def __str__(self):
        return f'Заказ {self.id}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name='Заказ')
    product = models.ForeignKey('Product', related_name='order_items', on_delete=models.CASCADE, verbose_name='Товар')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return str(self.id)


class ColorRef(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Название цвета')
    hex_code = models.CharField(max_length=7, verbose_name='HEX код', default='#000000')

    class Meta:
        verbose_name = 'Цвет (справочник)'
        verbose_name_plural = 'Цвета (справочник)'

    def __str__(self):
        return f'{self.name} ({self.hex_code})'


class OneClickOrder(models.Model):
    product = models.ForeignKey(
        Product,
        related_name='one_click_orders',
        on_delete=models.CASCADE,
        verbose_name='Товар'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Пользователь'
    )
    name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Имя покупателя'
    )
    phone = models.CharField(
        max_length=20,
        verbose_name='Телефон'
    )
    created = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата заявки'
    )
    processed = models.BooleanField(
        default=False,
        verbose_name='Обработана'
    )

    class Meta:
        ordering = ('-created',)
        verbose_name = 'Быстрый заказ'
        verbose_name_plural = 'Быстрые заказы'

    def __str__(self):
        return f'Быстрый заказ #{self.id} для {self.product}'
