from django.db import models

# Create your models here.

from django.db import models
from django.conf import settings
import uuid

# --- 1. Modelo de Configuración del Procesador ---


class PaymentProcessor(models.Model):
    """
    Define los procesadores de pago disponibles en el sistema.
    Ej: 'Stripe', 'PayPal', 'MercadoPago'.
    Esto permite habilitar o deshabilitar procesadores dinámicamente.
    """
    name = models.CharField(max_length=100, unique=True,
                            verbose_name="Nombre del Procesador")
    slug = models.SlugField(max_length=50, unique=True,
                            help_text="Identificador interno (ej. 'stripe')")
    is_active = models.BooleanField(
        default=True,
        verbose_name="Activo",
        help_text="Indica si este procesador está disponible en el checkout"
    )

    class Meta:
        verbose_name = "Procesador de Pago"
        verbose_name_plural = "Procesadores de Pago"
        ordering = ['name']

    def __str__(self):
        return self.name

# --- 2. Modelo Principal: El "Libro de Contabilidad" de Transacciones ---


class Payment(models.Model):
    """
    Representa una única transacción financiera (un cargo, un reembolso, etc.).
    Actúa como un libro de contabilidad (ledger) para cada pedido.
    """

    class TransactionType(models.TextChoices):
        """Define si la transacción es un cobro o una devolución."""
        CHARGE = 'CHARGE', 'Cobro'      # Un pago del cliente
        REFUND = 'REFUND', 'Reembolso'  # Una devolución de dinero al cliente

    class PaymentStatus(models.TextChoices):
        """Estado de la transacción reportado por el procesador."""
        PENDING = 'PENDING', 'Pendiente'    # La transacción está en proceso
        SUCCEEDED = 'SUCCEEDED', 'Exitosa'  # El pago se completó
        FAILED = 'FAILED', 'Fallida'        # El pago fue rechazado

    # --- Relaciones Clave ---
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.PROTECT,  # No permitir borrar un pedido si tiene pagos
        related_name="payments",
        verbose_name="Pedido"
    )
    processor = models.ForeignKey(
        PaymentProcessor,
        on_delete=models.PROTECT,
        verbose_name="Procesador"
    )

    # --- Identificación de la Transacción ---
    # Este es el ID que nos da el procesador (ej. Stripe 'pi_...' o 'ch_...')
    # Es la clave para reconciliación.
    processor_transaction_id = models.CharField(
        max_length=255,
        unique=True,
        db_index=True,
        verbose_name="ID de Transacción del Procesador"
    )

    # --- Detalles Financieros ---
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Monto de esta transacción (positivo para cobros, negativo para reembolsos)"
    )
    currency = models.CharField(
        max_length=3, default="MXN", verbose_name="Moneda")

    # --- Estado y Tipo ---
    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices,
        default=TransactionType.CHARGE,
        verbose_name="Tipo de Transacción"
    )
    status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        db_index=True,
        verbose_name="Estado del Pago"
    )

    # --- Auditoría y Depuración ---
    # Almacenar la respuesta completa del webhook del procesador es
    # invaluable para depurar problemas.
    raw_response = models.JSONField(
        blank=True,
        null=True,
        verbose_name="Respuesta del Procesador (JSON)"
    )

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Última Actualización")

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_transaction_type_display()} {self.get_status_display()} de {self.amount} {self.currency} (ID: {self.processor_transaction_id})'

# --- 3. Modelo Opcional: Bóveda de Métodos de Pago ---


class StoredPaymentMethod(models.Model):
    """
    Almacena una "referencia" o "token" a un método de pago guardado
    en la bóveda del procesador.

    Esto permite la funcionalidad de "Pagar con tarjeta guardada".
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payment_methods",
        verbose_name="Usuario"
    )
    processor = models.ForeignKey(
        PaymentProcessor,
        on_delete=models.CASCADE,
        verbose_name="Procesador"
    )

    # --- IDs del Procesador ---
    # ID del "Cliente" en el sistema del procesador (ej. Stripe 'cus_...')
    processor_customer_id = models.CharField(
        max_length=255,
        db_index=True,
        verbose_name="ID de Cliente del Procesador"
    )
    # ID del "Método de Pago" (la tarjeta) (ej. Stripe 'pm_...')
    processor_payment_method_id = models.CharField(
        max_length=255,
        unique=True,
        verbose_name="ID de Método de Pago del Procesador"
    )

    # --- Detalles de la Tarjeta (No Sensibles) ---
    # El procesador nos da esta información segura
    card_brand = models.CharField(
        max_length=50, blank=True, verbose_name="Marca (ej. Visa, Mastercard)")
    last_four_digits = models.CharField(
        max_length=4, blank=True, verbose_name="Últimos 4 dígitos")
    expire_month = models.PositiveSmallIntegerField(
        verbose_name="Mes de Expiración")
    expire_year = models.PositiveSmallIntegerField(
        verbose_name="Año de Expiración")

    is_default = models.BooleanField(
        default=False,
        verbose_name="Método predeterminado"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Método de Pago Guardado"
        verbose_name_plural = "Métodos de Pago Guardados"
        # Un usuario no puede tener el mismo token de tarjeta guardado dos veces
        unique_together = ('user', 'processor_payment_method_id')
        ordering = ['-is_default', 'created_at']

    def __str__(self):
        return f'{self.card_brand} terminada en {self.last_four_digits} ({self.user.username})'
