from django.contrib import admin
from .models import Country, State, Municipality, City, Zipcode, SettlementType, Settlement, Direccion


# --- Country Admin ---
@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']


# --- State Admin ---
@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ['name', 'country']
    list_filter = ['country']
    search_fields = ['name', 'country__name']
    ordering = ['country__name', 'name']


# --- Municipality Admin ---
@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = ['name', 'state', 'get_country']
    list_filter = ['state__country', 'state']
    search_fields = ['name', 'state__name', 'state__country__name']
    ordering = ['state__name', 'name']

    def get_country(self, obj):
        """Displays the country of the municipality."""
        return obj.state.country.name
    get_country.short_description = 'País'
    get_country.admin_order_field = 'state__country__name'


# --- City Admin ---
@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'municipality', 'get_state']
    list_filter = ['municipality__state__country',
                   'municipality__state', 'municipality']
    search_fields = ['name', 'municipality__name', 'municipality__state__name']
    ordering = ['name']

    def get_state(self, obj):
        """Displays the state of the city."""
        return obj.municipality.state.name
    get_state.short_description = 'Estado'
    get_state.admin_order_field = 'municipality__state__name'


# --- Zipcode Admin ---
@admin.register(Zipcode)
class ZipcodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'municipality', 'get_state']
    list_filter = ['municipality__state__country',
                   'municipality__state', 'municipality']
    search_fields = ['code', 'municipality__name', 'municipality__state__name']
    ordering = ['code']

    def get_state(self, obj):
        """Displays the state of the zipcode."""
        return obj.municipality.state.name
    get_state.short_description = 'Estado'
    get_state.admin_order_field = 'municipality__state__name'


# --- SettlementType Admin ---
@admin.register(SettlementType)
class SettlementTypeAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']
    ordering = ['name']


# --- Settlement Admin ---
@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ['name', 'settlement_type',
                    'zipcode', 'city', 'get_municipality']
    list_filter = ['settlement_type', 'zipcode__municipality__state__country',
                   'zipcode__municipality__state', 'zipcode__municipality']
    search_fields = ['name', 'zipcode__code', 'zipcode__municipality__name',
                     'city__name']
    ordering = ['zipcode__code', 'name']

    def get_municipality(self, obj):
        """Displays the municipality of the settlement."""
        return obj.zipcode.municipality.name
    get_municipality.short_description = 'Municipio'
    get_municipality.admin_order_field = 'zipcode__municipality__name'


# --- Direccion Admin ---
@admin.register(Direccion)
class DireccionAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'user', 'contact_name', 'contact_phone',
                    'is_default_shipping', 'is_default_billing']
    list_filter = ['is_default_shipping', 'is_default_billing',
                   'settlement__zipcode__municipality__state__country',
                   'settlement__zipcode__municipality__state']
    search_fields = ['user__username', 'user__email', 'contact_name', 'contact_phone',
                     'street', 'settlement__name', 'settlement__zipcode__code']
    readonly_fields = ['get_full_address']
    ordering = ['user__username', '-is_default_shipping']

    fieldsets = (
        ('Usuario', {
            'fields': ('user',)
        }),
        ('Ubicación', {
            'fields': ('settlement', 'street', 'exterior_number', 'interior_number')
        }),
        ('Contacto', {
            'fields': ('contact_name', 'contact_phone', 'references')
        }),
        ('Configuración', {
            'fields': ('is_default_shipping', 'is_default_billing')
        }),
        ('Vista Previa', {
            'fields': ('get_full_address',),
            'classes': ('collapse',)
        }),
    )

    def get_full_address(self, obj):
        """Displays the full formatted address."""
        return obj.get_full_address_string()
    get_full_address.short_description = 'Dirección Completa'
