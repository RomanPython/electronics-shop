from django.contrib import admin
from import_export import resources, fields
from import_export.admin import ImportExportModelAdmin
from import_export.widgets import ForeignKeyWidget
from .models import Post, Category, Comment


# ---------- Ресурс для категорий ----------
class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category
        fields = ('name', 'slug')
        import_id_fields = ('slug',)
        skip_unchanged = True
        report_skipped = False


# ---------- Ресурс для постов ----------
class PostResource(resources.ModelResource):
    category = fields.Field(
        column_name='category',
        attribute='category',
        widget=ForeignKeyWidget(Category, 'name')
    )

    class Meta:
        model = Post
        fields = ('category', 'title', 'slug', 'published', 'body', 'image')
        import_id_fields = ('slug',)
        skip_unchanged = True
        report_skipped = False

    def before_import_row(self, row, **kwargs):
        # Удаляем вычисляемые поля перед импортом
        for field in ['views', 'comments_count', 'likes_count', 'likes']:
            if field in row:
                del row[field]


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    resource_class = CategoryResource
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(ImportExportModelAdmin):
    resource_class = PostResource
    list_display = ("title", "category", "published", "views", "comments_count", "likes_count")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "body")
    list_filter = ("category", "published")
    date_hierarchy = "published"
    readonly_fields = ("views",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author_name", "post", "created")
