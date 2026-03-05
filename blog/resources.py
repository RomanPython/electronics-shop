from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from .models import Post, Category


class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category
        fields = ('name', 'slug')
        import_id_fields = ['slug']
        skip_unchanged = True
        report_skipped = False


class PostResource(resources.ModelResource):
    category = fields.Field(
        column_name='category',
        attribute='category',
        widget=ForeignKeyWidget(Category, 'name')
    )

    class Meta:
        model = Post
        fields = ('category', 'title', 'slug', 'published', 'body', 'image')
        import_id_fields = ['slug']
        skip_unchanged = True
        report_skipped = False

    def before_import_row(self, row, **kwargs):
        for field in ['views', 'comments_count', 'likes']:
            if field in row:
                del row[field]
