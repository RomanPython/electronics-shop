from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path('', views.post_list, name='post_list'),
    path('category/<slug:slug>/', views.post_list_by_category, name='post_list_by_category'),  # Статьи по категории
    path('post/<int:pk>/', views.post_detail, name='post_detail'),  # Одна статья
    path('post/<int:pk>/like/', views.like_post, name='like_post'),  # Лайк поста
    path('post/<int:pk>/like-toggle/', views.like_post_toggle, name='like_post_toggle'),  # ajax-эндпоинт для списка
    path('post/<int:pk>/comment/', views.add_comment, name='add_comment'),  # Добавление комментария
]
