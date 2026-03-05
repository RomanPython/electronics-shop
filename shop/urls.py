
from django.urls import path

from .views.common.base_views import home
from .views.common.info_views import delivery, guarantee, reviews, contacts
from .views.product.list_views import product_list
from .views.product.detail_views import product_detail, one_click_order, clear_viewed_products
from .views.product.viewed_views import viewed_list
from .views.cart.views_cart import cart_detail, add_to_cart, update_cart, remove_from_cart, clear_cart
from .views.user.auth_views import logout_view, register, login_view
from .views.user.subscribe_view import subscribe
from .views.user.profile_views import profile_view, profile_orders_view
from .views.order.order_create_views import order_create
from .views.favorites.favorites import favorites_list, toggle_favorite, clear_favorites
from .views.presentation.pres import presentation

app_name = 'shop'

urlpatterns = [
    path('', home, name='home'),
    path('delivery/', delivery, name='delivery'),
    path('guarantee/', guarantee, name='guarantee'),
    path('reviews/', reviews, name='reviews'),
    path('contacts/', contacts, name='contacts'),

    path('category/', product_list, name='catalog'),
    path('category/<slug:category_slug>/', product_list, name='product_list_by_category'),
    path('category/<slug:category_slug>/brand/<slug:brand_slug>/', product_list,
         name='product_list_by_category_and_brand'),
    path('product/<int:id>/<slug:slug>/', product_detail, name='product_detail'),

    path('one-click/<int:product_id>/', one_click_order, name='one_click_order'),
    path('clear-viewed/', clear_viewed_products, name='clear_viewed'),
    path('viewed/', viewed_list, name='viewed_list'),

    path('favorites/', favorites_list, name='favorites_list'),
    path('favorites/toggle/<int:product_id>/', toggle_favorite, name='toggle_favorite'),
    path('favorites/clear/', clear_favorites, name='clear_favorites'),

    path('profile/', profile_view, name='profile'),
    path('profile/orders/', profile_orders_view, name='profile_orders'),

    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', add_to_cart, name='cart_add'),
    path('cart/update/<int:product_id>/', update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='cart_remove'),
    path('cart/clear/', clear_cart, name='cart_clear'),

    path('subscribe/', subscribe, name='subscribe'),
    path('order/create/', order_create, name='order_create'),
    path('presentation/<int:slide>/', presentation, name='presentation'),
]