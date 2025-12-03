from django.contrib import admin
from .models import Category, ProductOption, ProductOptionValue, Product, Variant


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'created_at']
    list_filter = ['parent', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']
    date_hierarchy = 'created_at'


@admin.register(ProductOption)
class ProductOptionAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']
    ordering = ['name']


@admin.register(ProductOptionValue)
class ProductOptionValueAdmin(admin.ModelAdmin):
    list_display = ['option', 'value']
    list_filter = ['option']
    search_fields = ['value', 'option__name']
    ordering = ['option__name', 'value']


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 1
    fields = ['sku', 'name', 'price', 'stock', 'is_active']
    show_change_link = True


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active', 'category', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ['options']
    inlines = [VariantInline]
    ordering = ['-created_at', 'name']
    date_hierarchy = 'created_at'


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'product', 'sku', 'price', 'stock', 'is_active']
    list_filter = ['is_active', 'product__category', 'product']
    search_fields = ['sku', 'name', 'product__name']
    filter_horizontal = ['option_values']
    ordering = ['product__name', 'name']

    fieldsets = (
        ('Producto', {
            'fields': ('product',)
        }),
        ('Detalles de la Variante', {
            'fields': ('sku', 'name', 'option_values')
        }),
        ('Precio e Inventario', {
            'fields': ('price', 'stock', 'is_active')
        }),
    )
