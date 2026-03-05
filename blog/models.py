from django.db import models
from django.utils import timezone
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=30, unique=True)
    slug = models.SlugField(max_length=40, unique=True)

    def __str__(self):
        return self.name

class Post(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=260, unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="posts")
    published = models.DateTimeField(default=timezone.now)
    body = models.TextField()
    image = models.ImageField(upload_to="blog/posts/", blank=True, null=True)
    views = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title

    @property
    def comments_count(self):
        return self.comments.count()

    @property
    def likes_count(self):
        return self.likes.count()

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author_name = models.CharField(max_length=64)
    text = models.TextField()
    created = models.DateTimeField()  # ← Убрали auto_now_add=True

    def __str__(self):
        return f"Комментарий от {self.author_name} к \"{self.post.title}\""

class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created = models.DateTimeField()  # ← Убрали auto_now_add=True

    class Meta:
        unique_together = ('user', 'post')
