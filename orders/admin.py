from django.contrib import admin
from .models import Order, OrderItem


# --- Inline for OrderItems in Order Admin ---
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ['product_name', 'variant_name', 'sku',
              'quantity', 'price_at_purchase', 'get_total_price']
    readonly_fields = ['get_total_price']

    def get_total_price(self, obj):
        """Displays the total price for this order item."""
        if obj.pk:
            return f'${obj.total_price:.2f}'
        return '-'
    get_total_price.short_description = 'Total'


# --- Order Admin ---
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'status',
                    'grand_total', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at', 'updated_at', 'carrier']
    search_fields = ['order_number', 'user__username', 'user__email', 'contact_email',
                     'tracking_number', 'shipping_contact_name']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Identificación', {
            'fields': ('order_number', 'user', 'status')
        }),
        ('Totales', {
            'fields': ('items_total', 'shipping_cost', 'grand_total')
        }),
        ('Información de Contacto', {
            'fields': ('contact_email', 'contact_phone')
        }),
        ('Dirección de Envío', {
            'fields': ('shipping_contact_name', 'shipping_street', 'shipping_exterior_number',
                       'shipping_interior_number', 'shipping_references', 'shipping_settlement',
                       'shipping_zipcode', 'shipping_municipality', 'shipping_state', 'shipping_country')
        }),
        ('Seguimiento', {
            'fields': ('tracking_number', 'carrier')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def grand_total(self, obj):
        """Displays the grand total formatted."""
        return f'${obj.grand_total:.2f}'
    grand_total.short_description = 'Total General'
    grand_total.admin_order_field = 'grand_total'


# --- OrderItem Admin ---
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'order', 'product_name', 'variant_name', 'sku',
                    'quantity', 'price_at_purchase', 'get_total_price']
    list_filter = ['order__status', 'order__created_at']
    search_fields = ['sku', 'product_name', 'variant_name', 'order__order_number',
                     'order__user__username']
    readonly_fields = ['get_total_price']
    ordering = ['-order__created_at']

    fieldsets = (
        ('Pedido', {
            'fields': ('order', 'variant')
        }),
        ('Información del Producto', {
            'fields': ('product_name', 'variant_name', 'sku')
        }),
        ('Cantidad y Precio', {
            'fields': ('quantity', 'price_at_purchase', 'get_total_price')
        }),
    )

    def get_total_price(self, obj):
        """Displays the total price for this order item."""
        return f'${obj.total_price:.2f}'
    get_total_price.short_description = 'Precio Total'
