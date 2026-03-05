from django.shortcuts import get_object_or_404, render, redirect
from .models import Post, Category, Comment, Like
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Exists, OuterRef
from django.utils import timezone


def post_list(request, category_slug=None):
    sort = request.GET.get('sort', 'popular')
    query = request.GET.get('q', '')
    categories = Category.objects.all()
    category = None

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        posts_qs = Post.objects.filter(category=category)
    else:
        posts_qs = Post.objects.all()

    if query:
        posts_qs = posts_qs.filter(
            Q(title__icontains=query) | Q(body__icontains=query)
        )

    # Сортировка
    if sort == 'new':
        posts_qs = posts_qs.order_by('-published')
    else:
        posts_qs = posts_qs.order_by('-views', '-published')

    # Пагинация
    paginator = Paginator(posts_qs, 10)
    page = request.GET.get('page')
    posts = paginator.get_page(page)

    # Добавляем информацию о лайках
    for post in posts:
        post.cached_likes_count = post.likes.count()
        post.cached_comments_count = post.comments.count()

        if request.user.is_authenticated:
            post.user_has_liked = post.likes.filter(user=request.user).exists()
        else:
            post.user_has_liked = False

    context = {
        'categories': categories,
        'category': category,
        'posts': posts,
        'current_sort': sort,
    }
    return render(request, 'blog/post_list.html', context)


def post_list_by_category(request, slug):
    return post_list(request, category_slug=slug)


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)

    if request.method == 'GET':
        Post.objects.filter(pk=pk).update(views=post.views + 1)
        post.refresh_from_db()

    comments = post.comments.all().order_by('created')

    categories = Category.objects.all()

    post.cached_likes_count = post.likes.count()
    post.cached_comments_count = comments.count()

    if request.user.is_authenticated:
        post.user_has_liked = post.likes.filter(user=request.user).exists()
    else:
        post.user_has_liked = False

    context = {
        'post': post,
        'comments': comments,
        'categories': categories,
    }
    return render(request, 'blog/post_detail.html', context)


@require_POST
@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    text = request.POST.get('text', '').strip()

    if not text:
        return HttpResponseBadRequest("Комментарий не может быть пустым")

    Comment.objects.create(
        post=post,
        author_name=request.user.get_full_name() or request.user.username,
        text=text,
        created=timezone.now()
    )
    return redirect('blog:post_detail', pk=pk)


@require_POST
@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(
        user=request.user,
        post=post,
        defaults={'created': timezone.now()}
    )
    if not created:
        like.delete()
    return redirect('blog:post_detail', pk=pk)


@require_POST
@login_required
def like_post_toggle(request, pk):
    post = get_object_or_404(Post, pk=pk)

    try:
        like = Like.objects.get(user=request.user, post=post)
        like.delete()
        liked = False
    except Like.DoesNotExist:
        # Если лайка нет - создаем
        Like.objects.create(
            user=request.user,
            post=post,
            created=timezone.now()
        )
        liked = True

    likes_count = post.likes.count()

    return JsonResponse({
        'liked': liked,
        'likes_count': likes_count
    })
