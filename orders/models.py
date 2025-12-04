from django.db import models

# Create your models here.

import uuid as stdlib_uuid
from uuid_utils import uuid7 as uuid_utils_uuid7
from django.db import models
from django.conf import settings


# Wrapper function to ensure UUID7 is compatible with Django's UUIDField
def uuid7():
    """Generate a UUID7 and convert it to standard Python UUID."""
    return stdlib_uuid.UUID(str(uuid_utils_uuid7()))


class Order(models.Model):
    """
    Representa el encabezado de un pedido.
    Almacena un "snapshot" (foto) de la información del cliente,
    dirección y totales al momento de la compra.
    """

    class OrderStatus(models.TextChoices):
        """Define los estados posibles de un pedido."""
        PENDING = 'PENDING', 'Pendiente de Pago'
        PAID = 'PAID', 'Pagado'
        SHIPPED = 'SHIPPED', 'Enviado'
        DELIVERED = 'DELIVERED', 'Entregado'
        CANCELLED = 'CANCELLED', 'Cancelado'

    # --- Identificación y Cliente ---
    order_number = models.UUIDField(
        default=uuid7,
        editable=False,
        unique=True,
        db_index=True,
        verbose_name="Número de Pedido"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # No borrar pedidos si el usuario se elimina
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Cliente"
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        verbose_name="Estado del Pedido"
    )

    # --- Totales (Snapshot de Precios) ---
    items_total = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Total de Artículos")
    shipping_cost = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Costo de Envío")
    grand_total = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Total General")

    # --- Información de Contacto (Snapshot) ---
    contact_email = models.EmailField(verbose_name="Email de Contacto")
    contact_phone = models.CharField(
        max_length=20, verbose_name="Teléfono de Contacto")

    # --- Dirección de Envío (Snapshot) ---
    # Desnormalizado intencionalmente para mantener el historial
    shipping_contact_name = models.CharField(
        max_length=255, verbose_name="Nombre de Contacto (Envío)")
    shipping_street = models.CharField(
        max_length=255, verbose_name="Calle (Envío)")
    shipping_exterior_number = models.CharField(
        max_length=50, verbose_name="Num. Exterior (Envío)")
    shipping_interior_number = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Num. Interior (Envío)")
    shipping_references = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Referencias (Envío)")
    shipping_settlement = models.CharField(
        max_length=150, verbose_name="Asentamiento (Envío)")
    shipping_zipcode = models.CharField(
        max_length=10, verbose_name="C.P. (Envío)")
    shipping_municipality = models.CharField(
        max_length=150, verbose_name="Municipio (Envío)")
    shipping_state = models.CharField(
        max_length=100, verbose_name="Estado (Envío)")
    shipping_country = models.CharField(
        max_length=100, verbose_name="País (Envío)")

    # --- Seguimiento ---
    tracking_number = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="Número de Seguimiento")
    carrier = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Paquetería")

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Última Actualización")

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-created_at']

    def __str__(self):
        return f'Pedido {self.order_number} - {self.get_status_display()}'

    def set_shipping_address(self, direccion: 'shipping.Direccion'):
        """
        Toma una instancia de 'shipping.Direccion' y copia sus datos
        a los campos de snapshot de este pedido.
        """
        sett = direccion.settlement
        zipcode = sett.zipcode
        municipality = zipcode.municipality
        state = municipality.state
        country = state.country

        self.shipping_contact_name = direccion.contact_name
        self.shipping_street = direccion.street
        self.shipping_exterior_number = direccion.exterior_number
        self.shipping_interior_number = direccion.interior_number
        self.shipping_references = direccion.references
        self.shipping_settlement = sett.name
        self.shipping_zipcode = zipcode.code
        self.shipping_municipality = municipality.name
        self.shipping_state = state.name
        self.shipping_country = country.name
        self.contact_phone = direccion.contact_phone
        # Asumimos que el email de contacto se toma del usuario
        if self.user:
            self.contact_email = self.user.email


class OrderItem(models.Model):
    """
    Representa una línea de producto dentro de un Pedido.
    Almacena un "snapshot" del precio y nombre del producto.
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Pedido"
    )

    # --- Referencia al Producto ---
    # Usamos SET_NULL para que si la variante se borra, el historial del pedido
    # no se vea afectado. Los campos de snapshot de abajo preservan la info.
    variant = models.ForeignKey(
        'products.Variant',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Variante"
    )

    # --- Snapshot de Producto (Desnormalizado) ---
    product_name = models.CharField(
        max_length=255, verbose_name="Nombre del Producto")
    variant_name = models.CharField(
        max_length=255, blank=True, verbose_name="Nombre de Variante (ej. Rojo, M)")
    sku = models.CharField(max_length=100, db_index=True, verbose_name="SKU")

    # --- Snapshot de Precio y Cantidad ---
    quantity = models.PositiveIntegerField(verbose_name="Cantidad")
    price_at_purchase = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Precio (al momento de compra)"
    )

    @property
    def total_price(self):
        """Calcula el precio total para esta línea de ítem."""
        return self.quantity * self.price_at_purchase

    class Meta:
        verbose_name = "Línea de Pedido"
        verbose_name_plural = "Líneas de Pedido"
        # Un pedido no debe tener dos veces la misma SKU
        unique_together = ('order', 'sku')

    def __str__(self):
        return f'{self.quantity} x {self.sku} @ ${self.price_at_purchase}'
