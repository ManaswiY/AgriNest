from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import get_language
from .models import Category, Product, ProductImage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('get_display_name', 'image_preview')
    search_fields = ('name', 'name_te')

    def get_display_name(self, obj):
        lang = get_language()
        return obj.name_te if lang == 'te' else obj.name
    get_display_name.short_description = 'Name'

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:48px;"/>', obj.image.url)
        return "-"
    image_preview.short_description = 'Image'

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ('thumb',)
    fields = ('image','alt','thumb')

    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:60px;" />', obj.image.url)
        return "-"
    thumb.short_description = "Preview"

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('get_display_name', 'sku', 'category', 'price', 'stock', 'owner', 'featured', 'main_image_preview')
    search_fields = ('name','name_te','sku','description','description_te')
    list_filter = ('category','season_tag','is_wholesale','featured','is_active')
    inlines = [ProductImageInline]
    readonly_fields = ('main_image_preview',)

    fieldsets = (
        (None, {'fields': ('name','name_te','sku','category','description','description_te')}),
        ('Pricing & Stock', {'fields': ('price','mrp','stock','unit','min_order_qty','is_wholesale','wholesale_price')}),
        ('Media & Meta', {'fields': ('owner','season_tag','featured','is_active','main_image_preview','main_image')}),
    )

    def get_display_name(self, obj):
        lang = get_language()
        return obj.name_te if lang == 'te' else obj.name
    get_display_name.short_description = 'Name'

    def main_image_preview(self, obj):
        if obj.main_image:
            return format_html('<img src="{}" style="height:80px;" />', obj.main_image.url)
        return "-"
    main_image_preview.short_description = 'Main Image'