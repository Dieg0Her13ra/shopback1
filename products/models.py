from django.db import models

# Create your models here.

from django.db import models
from django.utils.text import slugify


class Category(models.Model):
    """
    Modelo para categorías de productos, con soporte para
    jerarquías (categoría padre/subcategorías).
    """
    name = models.CharField(max_length=255, unique=True,
                            help_text="Nombre de la categoría")
    slug = models.SlugField(max_length=255, unique=True, blank=True,
                            help_text="URL amigable (se genera automáticamente)")
    description = models.TextField(
        blank=True, null=True, help_text="Descripción opcional para la categoría")
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subcategories',
        help_text="Categoría padre (si es una subcategoría)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['name']

    def save(self, *args, **kwargs):
        """Genera el slug automáticamente si no se provee."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        """Representación en string del modelo."""
        return self.name


class ProductOption(models.Model):
    """
    Define un tipo de opción configurable para un producto.
    Ejemplos: 'Color', 'Talla', 'Almacenamiento', 'Material'.
    """
    name = models.CharField(max_length=100, unique=True,
                            help_text="Nombre de la opción (ej. 'Talla', 'Color')")

    class Meta:
        verbose_name = "Opción de Producto"
        verbose_name_plural = "Opciones de Producto"
        ordering = ['name']

    def __str__(self):
        return self.name


class ProductOptionValue(models.Model):
    """
    Define un valor específico para una ProductOption.
    Ejemplo: Si ProductOption es 'Color', un valor sería 'Rojo'.
    Si ProductOption es 'Talla', un valor sería 'Grande'.
    """
    option = models.ForeignKey(
        ProductOption,
        on_delete=models.CASCADE,
        related_name='values',
        help_text="La opción a la que pertenece este valor (ej. 'Color')"
    )
    value = models.CharField(
        max_length=100, help_text="El valor específico (ej. 'Rojo', 'Grande', '128GB')")

    class Meta:
        verbose_name = "Valor de Opción"
        verbose_name_plural = "Valores de Opción"
        # Asegura que no puedas tener "Color: Rojo" dos veces
        unique_together = ('option', 'value')
        ordering = ['option__name', 'value']

    def __str__(self):
        """Devuelve 'Opción: Valor' (ej. 'Color: Rojo')"""
        return f'{self.option.name}: {self.value}'


class Product(models.Model):
    """
    El modelo de producto principal.
    Este es el "contenedor" para las variantes.
    (ej. 'Camiseta Logo Clásico', 'iPhone 15 Pro').
    """
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        help_text="Categoría principal del producto"
    )
    name = models.CharField(max_length=255, help_text="Nombre del producto")
    slug = models.SlugField(max_length=255, unique=True, blank=True,
                            help_text="URL amigable (se genera automáticamente)")
    description = models.TextField(
        blank=True, null=True, help_text="Descripción detallada del producto")

    # Define qué opciones usa este producto.
    # Ej: Una camiseta usa "Talla" y "Color".
    # Un teléfono usa "Almacenamiento" y "Color".
    options = models.ManyToManyField(
        ProductOption,
        blank=True,
        help_text="Opciones que este producto utiliza (ej. Talla, Color)"
    )

    is_active = models.BooleanField(
        default=True, db_index=True, help_text="Indica si el producto está visible en la tienda")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['-created_at', 'name']
        indexes = [
            models.Index(fields=['slug', 'is_active']),
        ]

    def save(self, *args, **kwargs):
        """Genera el slug automáticamente si no se provee."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Variant(models.Model):
    """
    Representa una variante específica de un Producto.
    Este es el artículo real que se vende y se rastrea en inventario.
    (ej. 'Camiseta Logo Clásico - Rojo, Grande').
    """
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants',
        help_text="Producto padre al que pertenece esta variante"
    )
    sku = models.CharField(max_length=100, unique=True,
                           help_text="SKU (Stock Keeping Unit) único para esta variante")
    name = models.CharField(
        max_length=255,
        blank=True,
        help_text="Nombre opcional para la variante (ej. 'Rojo, Grande'). Se puede generar automáticamente."
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Precio de esta variante específica"
    )
    stock = models.PositiveIntegerField(
        default=0, help_text="Cantidad de inventario disponible")

    # Define esta variante.
    # Ej: [Valor('Color: Rojo'), Valor('Talla: Grande')]
    option_values = models.ManyToManyField(
        ProductOptionValue,
        help_text="Valores de opción que definen esta variante específica"
    )

    is_active = models.BooleanField(
        default=True, help_text="Indica si esta variante está disponible para la venta")

    class Meta:
        verbose_name = "Variante"
        verbose_name_plural = "Variantes"
        ordering = ['product__name', 'name']

    def __str__(self):
        """
        Genera un nombre descriptivo para la variante.
        Ej: 'Camiseta Logo Clásico (Rojo, Grande)'
        """
        # Intenta generar el nombre a partir de los valores de opción
        try:
            # .all() es necesario si el objeto es nuevo
            values = self.option_values.select_related(
                'option').order_by('option__name')
            value_names = ", ".join([v.value for v in values])
            if value_names:
                return f'{self.product.name} ({value_names})'
        except Exception:
            # Puede fallar si la relación m2m aún no está guardada
            pass

        # Fallback si no hay valores o hay un error
        if self.name:
            return f'{self.product.name} ({self.name})'

        return f'{self.product.name} (Variante SKU: {self.sku})'

    def get_generated_name(self):
        """
        Sincroniza el campo 'name' con los valores de opción.
        """
        values = self.option_values.select_related(
            'option').order_by('option__name')
        return ", ".join([v.value for v in values])

    def save(self, *args, **kwargs):
        """
        Opcional: Genera automáticamente el campo 'name' si está vacío,
        basado en los valores de opción.
        Nota: Esto funciona mejor si se guarda la relación m2m primero
        o se usa una señal post_save.
        """
        if not self.name and self.pk:  # Solo si ya existe y tiene valores
            self.name = self.get_generated_name()
        super().save(*args, **kwargs)
