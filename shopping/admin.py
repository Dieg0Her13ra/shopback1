from django.contrib import admin
from .models import Cart, CartItem


# --- Inline for CartItems in Cart Admin ---
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ['variant', 'quantity', 'total_price', 'added_at']
    readonly_fields = ['total_price', 'added_at']

    def total_price(self, obj):
        """Displays the total price for this cart item."""
        if obj.pk:
            return f'${obj.total_price:.2f}'
        return '-'
    total_price.short_description = 'Total'


# --- Cart Admin ---
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'user', 'total_items',
                    'total_cost', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['uuid', 'user__username', 'user__email']
    readonly_fields = ['uuid', 'created_at',
                       'updated_at', 'total_items', 'total_cost']
    inlines = [CartItemInline]
    ordering = ['-updated_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Identificación', {
            'fields': ('uuid', 'user')
        }),
        ('Resumen', {
            'fields': ('total_items', 'total_cost')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def total_items(self, obj):
        """Displays the total number of items in the cart."""
        return obj.total_items
    total_items.short_description = 'Total de Artículos'

    def total_cost(self, obj):
        """Displays the total cost of the cart."""
        return f'${obj.total_cost:.2f}'
    total_cost.short_description = 'Costo Total'


# --- CartItem Admin ---
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'cart', 'variant',
                    'quantity', 'get_total_price', 'added_at']
    list_filter = ['added_at', 'cart__user']
    search_fields = ['cart__uuid', 'cart__user__username',
                     'variant__sku', 'variant__product__name']
    readonly_fields = ['added_at', 'get_total_price']
    ordering = ['-added_at']
    date_hierarchy = 'added_at'

    fieldsets = (
        ('Carrito y Producto', {
            'fields': ('cart', 'variant')
        }),
        ('Cantidad y Precio', {
            'fields': ('quantity', 'get_total_price')
        }),
        ('Fecha', {
            'fields': ('added_at',)
        }),
    )

    def get_total_price(self, obj):
        """Displays the total price for this cart item."""
        return f'${obj.total_price:.2f}'
    get_total_price.short_description = 'Precio Total'
