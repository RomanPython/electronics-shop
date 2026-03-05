from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from .models import Product, Smartwatch, Category, ColorRef

# для категорий
class CategoryResource(resources.ModelResource):
    name = fields.Field(column_name='name', attribute='name')
    slug = fields.Field(column_name='slug', attribute='slug')
    image = fields.Field(column_name='image', attribute='image')

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'image')
        export_order = ('id', 'name', 'slug', 'image')


# товары
class ProductResource(resources.ModelResource):
    category = fields.Field(
        column_name='category',
        attribute='category',
        widget=ForeignKeyWidget(Category, 'name')
    )
    brand = fields.Field(column_name='brand', attribute='brand')
    model = fields.Field(column_name='model', attribute='model')
    name = fields.Field(column_name='name', attribute='name')
    color = fields.Field(column_name='color', attribute='color')
    storage = fields.Field(column_name='storage', attribute='storage')
    price = fields.Field(column_name='price', attribute='price')
    description = fields.Field(column_name='description', attribute='description')
    stock = fields.Field(column_name='stock', attribute='stock')
    available = fields.Field(column_name='available', attribute='available')

    # четыре изображения из Excel: image1..image4
    image1 = fields.Field(column_name='image1', attribute='image1')
    image2 = fields.Field(column_name='image2', attribute='image2')
    image3 = fields.Field(column_name='image3', attribute='image3')
    image4 = fields.Field(column_name='image4', attribute='image4')

    class Meta:
        model = Product
        fields = (
            'category', 'brand', 'model', 'name',
            'color', 'storage', 'price',
            'description', 'stock', 'available',
            'image1', 'image2', 'image3', 'image4',
        )
        export_order = (
            'category', 'brand', 'model', 'name',
            'color', 'storage', 'price',
            'description', 'stock', 'available',
            'image1', 'image2', 'image3', 'image4',
        )

    def get_import_id_fields(self):
        return ()


# умные часы
class SmartwatchResource(resources.ModelResource):
    category = fields.Field(
        column_name='category',
        attribute='category',
        widget=ForeignKeyWidget(Category, 'name')
    )
    brand = fields.Field(column_name='brand', attribute='brand')
    model = fields.Field(column_name='model', attribute='model')
    name = fields.Field(column_name='name', attribute='name')
    dial_size = fields.Field(column_name='dial_size', attribute='dial_size')
    color = fields.Field(column_name='color', attribute='color')
    description = fields.Field(column_name='description', attribute='description')
    price = fields.Field(column_name='price', attribute='price')
    stock = fields.Field(column_name='stock', attribute='stock')
    available = fields.Field(column_name='available', attribute='available')

    image1 = fields.Field(column_name='image1', attribute='image1')
    image2 = fields.Field(column_name='image2', attribute='image2')
    image3 = fields.Field(column_name='image3', attribute='image3')
    image4 = fields.Field(column_name='image4', attribute='image4')

    class Meta:
        model = Smartwatch
        fields = (
            'category', 'brand', 'model', 'name',
            'dial_size', 'color', 'description',
            'price', 'stock', 'available',
            'image1', 'image2', 'image3', 'image4',
        )
        export_order = (
            'category', 'brand', 'model', 'name',
            'dial_size', 'color', 'description',
            'price', 'stock', 'available',
            'image1', 'image2', 'image3', 'image4',
        )

    def get_import_id_fields(self):
        return ()


# справочник цветов
class ColorRefResource(resources.ModelResource):
    # колонка color в Excel -> поле name
    name = fields.Field(column_name='color', attribute='name')
    # колонка hex в Excel -> поле hex_code
    hex_code = fields.Field(column_name='hex', attribute='hex_code')

    class Meta:
        model = ColorRef
        fields = ('id', 'name', 'hex_code')
        export_order = ('id', 'name', 'hex_code')

    def get_import_id_fields(self):
        return ('name',)
