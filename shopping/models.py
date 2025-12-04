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


# --- 1. Modelo de Carrito de Compras (Contenedor) ---
# Representa el carrito de un usuario, ya sea autenticado o un visitante.


class Cart(models.Model):
    """
    Un Carrito de Compras.

    - Se asocia 1 a 1 con un Usuario (si está logueado).
    - Usa un UUID para identificar carritos de invitados (guardado en la sesión).
    - Contiene múltiples CartItems.
    """

    # Usamos un UUID para poder identificar carritos de invitados (anónimos)
    # de forma segura a través de la sesión del usuario.
    uuid = models.UUIDField(
        default=uuid7,
        editable=False,
        unique=True,
        db_index=True,
        help_text="Identificador único para el carrito (usado para invitados)"
    )

    # Un usuario solo puede tener UN carrito activo.
    # Si el usuario es anónimo (invitado), este campo será Null.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='cart',
        help_text="Usuario propietario del carrito (si está autenticado)"
    )

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha de creación")
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Última actualización")

    class Meta:
        verbose_name = "Carrito de Compras"
        verbose_name_plural = "Carritos de Compras"
        ordering = ['-updated_at']

    def __str__(self):
        """Representación en string del modelo."""
        if self.user:
            return f'Carrito de {self.user.get_username()}'
        return f'Carrito de Invitado ({str(self.uuid)[:8]}...)'

    @property
    def total_items(self):
        """Calcula la cantidad total de artículos en el carrito."""
        # Suma la 'quantity' de todos los items relacionados.
        return sum(item.quantity for item in self.items.all())

    @property
    def total_cost(self):
        """Calcula el costo total de todos los artículos en el carrito."""
        # Suma el precio total de cada línea de item.
        return sum(item.total_price for item in self.items.all())

# --- 2. Modelo de Ítems del Carrito (Líneas de Producto) ---
# Representa un producto (Variante) específico dentro de un Carrito.


class CartItem(models.Model):
    """
    Un ítem (línea de producto) dentro de un Carrito de Compras.

    - Pertenece a un 'Cart'.
    - Apunta a una 'Variant' específica de la app 'products'.
    - Define la cantidad de esa variante.
    """

    # Relación directa al carrito al que pertenece.
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Carrito"
    )

    # --- Relación Clave Inter-Aplicación ---
    # Apuntamos a 'products.Variant', asumiendo que 'products' es el nombre
    # de la app y 'Variant' es el modelo que tiene el SKU y el precio.
    variant = models.ForeignKey(
        'products.Variant',
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name="Variante de Producto"
    )

    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="Cantidad"
    )

    added_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha en que se agregó")

    class Meta:
        verbose_name = "Ítem del Carrito"
        verbose_name_plural = "Ítems del Carrito"

        # --- Regla de Negocio ---
        # No permitimos dos líneas separadas para la misma variante en el mismo carrito.
        # Si el usuario agrega la misma variante, se debe incrementar la 'quantity'
        # de la línea existente.
        unique_together = ('cart', 'variant')
        ordering = ['added_at']

    def __str__(self):
        """Representación en string del modelo."""
        try:
            return f'{self.quantity} x "{self.variant.product.name} ({self.variant.name})"'
        except (AttributeError, CartItem.ObjectDoesNotExist):
            return f'{self.quantity} x [Variante Eliminada]'

    @property
    def total_price(self):
        """Calcula el precio total para esta línea de ítem."""
        # Multiplica la cantidad por el precio de la variante.
        return self.quantity * self.variant.price
