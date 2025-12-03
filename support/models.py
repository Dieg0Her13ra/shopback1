from django.db import models

# Create your models here.

import uuid
from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

# --- 1. Modelo de Configuración: Categorías de Soporte ---


class SupportCategory(models.Model):
    """
    Define los tipos de solicitudes de soporte que un cliente puede iniciar.
    Ej: "Solicitud de Reembolso", "Solicitud de Cancelación", 
        "Problema de Envío", "Pregunta sobre Producto", "Otro".
    """
    name = models.CharField(max_length=100, unique=True,
                            verbose_name="Nombre de la Categoría")
    slug = models.SlugField(max_length=100, unique=True,
                            help_text="Identificador interno (ej. 'refund_request')")
    description = models.TextField(
        blank=True, null=True, verbose_name="Descripción Interna")

    class Meta:
        verbose_name = "Categoría de Soporte"
        verbose_name_plural = "Categorías de Soporte"
        ordering = ['name']

    def __str__(self):
        return self.name

# --- 2. Modelo Principal: El Ticket de Soporte ---


class SupportTicket(models.Model):
    """
    Representa un "caso" o "ticket" de soporte iniciado por un cliente.
    Este modelo es el "encabezado" del caso.
    """

    class TicketStatus(models.TextChoices):
        OPEN = 'OPEN', 'Abierto'
        IN_PROGRESS = 'IN_PROGRESS', 'En Progreso'
        PENDING_CUSTOMER = 'PENDING_CUSTOMER', 'En espera (Cliente)'
        RESOLVED = 'RESOLVED', 'Resuelto'
        CLOSED = 'CLOSED', 'Cerrado'

    class TicketPriority(models.TextChoices):
        LOW = 'LOW', 'Baja'
        MEDIUM = 'MEDIUM', 'Media'
        HIGH = 'HIGH', 'Alta'
        URGENT = 'URGENT', 'Urgente'

    # --- Identificación del Ticket ---
    ticket_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        db_index=True,
        verbose_name="ID de Ticket"
    )
    subject = models.CharField(max_length=255, verbose_name="Asunto")

    # --- Propietarios del Ticket ---
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="support_tickets",
        verbose_name="Cliente"
    )
    # Agente de soporte asignado al caso
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
        verbose_name="Agente Asignado",
        limit_choices_to={'is_staff': True}  # Solo el staff puede ser asignado
    )

    # --- Estado y Clasificación ---
    category = models.ForeignKey(
        SupportCategory,
        on_delete=models.PROTECT,
        related_name="tickets",
        verbose_name="Categoría"
    )
    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.OPEN,
        db_index=True,
        verbose_name="Estado"
    )
    priority = models.CharField(
        max_length=10,
        choices=TicketPriority.choices,
        default=TicketPriority.MEDIUM,
        db_index=True,
        verbose_name="Prioridad"
    )

    # --- Relación Genérica (La parte clave) ---
    # Esto nos permite vincular este ticket a CUALQUIER otro modelo
    # (un Pedido, un Pago, un Producto, etc.)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Tipo de Objeto Relacionado"
    )
    object_id = models.CharField(
        max_length=255,  # Usar CharField o UUIDField si los PKs no son enteros
        null=True,
        blank=True,
        db_index=True,
        verbose_name="ID de Objeto Relacionado"
    )
    content_object = GenericForeignKey('content_type', 'object_id')

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha de Creación")
    # Se actualiza con cada mensaje nuevo
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Última Actualización")

    class Meta:
        verbose_name = "Ticket de Soporte"
        verbose_name_plural = "Tickets de Soporte"
        # Los tickets más recientemente actualizados primero
        ordering = ['-updated_at']

    def __str__(self):
        return f'Ticket #{str(self.ticket_id)[:8]}... ({self.user.username}) - {self.subject}'

# --- 3. Modelo de Hilo: La Conversación ---


class SupportMessage(models.Model):
    """
    Representa un mensaje individual dentro de un SupportTicket.
    Puede ser del cliente o de un agente de soporte.
    """
    ticket = models.ForeignKey(
        SupportTicket,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="Ticket"
    )
    # El autor del mensaje (puede ser el cliente o un agente de staff)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="support_messages",
        verbose_name="Autor del Mensaje"
    )
    message = models.TextField(verbose_name="Mensaje")

    # Útil para que los clientes suban fotos de productos dañados, etc.
    attachment = models.FileField(
        upload_to='support_attachments/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name="Archivo Adjunto"
    )

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Fecha de Envío")

    class Meta:
        verbose_name = "Mensaje de Soporte"
        verbose_name_plural = "Mensajes de Soporte"
        # Los mensajes se muestran en orden cronológico
        ordering = ['created_at']

    def __str__(self):
        return f'Mensaje de {self.user.username} en Ticket {self.ticket.ticket_id}'

    def save(self, *args, **kwargs):
        """
        Al guardar un nuevo mensaje, "tocamos" el ticket padre 
        para actualizar su campo 'updated_at'.
        """
        super().save(*args, **kwargs)
        # Actualizar el timestamp del ticket padre para que suba en las listas
        self.ticket.save(update_fields=['updated_at'])
