from django.contrib import admin
from .models import PaymentProcessor, Payment, StoredPaymentMethod


# --- PaymentProcessor Admin ---
@admin.register(PaymentProcessor)
class PaymentProcessorAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']


# --- Payment Admin ---
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['processor_transaction_id', 'order', 'processor', 'transaction_type',
                    'status', 'get_amount', 'currency', 'created_at']
    list_filter = ['status', 'transaction_type',
                   'processor', 'currency', 'created_at']
    search_fields = ['processor_transaction_id', 'order__order_number',
                     'order__user__username', 'order__contact_email']
    readonly_fields = ['created_at', 'updated_at', 'raw_response']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Relaciones', {
            'fields': ('order', 'processor')
        }),
        ('Identificación', {
            'fields': ('processor_transaction_id',)
        }),
        ('Detalles Financieros', {
            'fields': ('amount', 'currency', 'transaction_type', 'status')
        }),
        ('Respuesta del Procesador', {
            'fields': ('raw_response',),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def get_amount(self, obj):
        """Displays the amount formatted with currency."""
        return f'${obj.amount:.2f}'
    get_amount.short_description = 'Monto'
    get_amount.admin_order_field = 'amount'


# --- StoredPaymentMethod Admin ---
@admin.register(StoredPaymentMethod)
class StoredPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'user', 'processor', 'card_brand', 'last_four_digits',
                    'get_expiration', 'is_default', 'created_at']
    list_filter = ['is_default', 'processor', 'card_brand', 'created_at']
    search_fields = ['user__username', 'user__email', 'processor_customer_id',
                     'processor_payment_method_id', 'last_four_digits']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['user', '-is_default', '-created_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Usuario y Procesador', {
            'fields': ('user', 'processor')
        }),
        ('IDs del Procesador', {
            'fields': ('processor_customer_id', 'processor_payment_method_id')
        }),
        ('Detalles de la Tarjeta', {
            'fields': ('card_brand', 'last_four_digits', 'expire_month', 'expire_year')
        }),
        ('Configuración', {
            'fields': ('is_default',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def get_expiration(self, obj):
        """Displays the expiration date."""
        return f'{obj.expire_month:02d}/{obj.expire_year}'
    get_expiration.short_description = 'Expiración'
