from django.db import models

# Create your models here.

from django.db import models
from django.conf import settings

# --- Catálogos de Alto Nivel ---


class Country(models.Model):
    """(Paises) Ej: México, Estados Unidos"""
    name = models.CharField(max_length=100, unique=True,
                            verbose_name="Nombre del País")
    code = models.CharField(max_length=3, unique=True,
                            verbose_name="Código (ej. MEX, USA)")

    class Meta:
        verbose_name = "País"
        verbose_name_plural = "Países"
        ordering = ['name']

    def __str__(self):
        return self.name


class State(models.Model):
    """(Estados) Ej: Ciudad de México, Jalisco"""
    name = models.CharField(max_length=100, verbose_name="Nombre del Estado")
    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, related_name="states", verbose_name="País")

    class Meta:
        verbose_name = "Estado"
        verbose_name_plural = "Estados"
        # No puede haber dos "Jalisco" en "México"
        unique_together = ('name', 'country')
        ordering = ['country__name', 'name']

    def __str__(self):
        return f'{self.name}, {self.country.name}'


class Municipality(models.Model):
    """(Municipios) Ej: Naucalpan de Juárez, Guadalajara"""
    name = models.CharField(
        max_length=150, verbose_name="Nombre del Municipio")
    state = models.ForeignKey(State, on_delete=models.PROTECT,
                              related_name="municipalities", verbose_name="Estado")

    class Meta:
        verbose_name = "Municipio"
        verbose_name_plural = "Municipios"
        unique_together = ('name', 'state')
        ordering = ['state__name', 'name']

    def __str__(self):
        return f'{self.name}, {self.state.name}'


class City(models.Model):
    """(Ciudades) Opcional, como se solicitó. Ej: Cancún (Municipio: Benito Juárez)"""
    name = models.CharField(max_length=150, verbose_name="Nombre de la Ciudad")
    municipality = models.ForeignKey(
        Municipality, on_delete=models.PROTECT, related_name="cities", verbose_name="Municipio")

    class Meta:
        verbose_name = "Ciudad"
        verbose_name_plural = "Ciudades"
        unique_together = ('name', 'municipality')
        ordering = ['name']

    def __str__(self):
        return f'{self.name}, {self.municipality.name}'

# --- Catálogos de Nivel Asentamiento/Postal ---


class Zipcode(models.Model):
    """(Codigos Postales) Ej: 53100"""
    code = models.CharField(max_length=10, db_index=True,
                            verbose_name="Código Postal")
    # Un CP puede estar en un municipio, pero los asentamientos dentro de él pueden
    # pertenecer a diferentes ciudades (si aplica).
    municipality = models.ForeignKey(
        Municipality, on_delete=models.PROTECT, related_name="zipcodes", verbose_name="Municipio")

    class Meta:
        verbose_name = "Código Postal"
        verbose_name_plural = "Códigos Postales"
        unique_together = ('code', 'municipality')
        ordering = ['code']

    def __str__(self):
        return self.code


class SettlementType(models.Model):
    """(Tipos de Asentamiento) Ej: Colonia, Fraccionamiento, Barrio"""
    name = models.CharField(max_length=100, unique=True,
                            verbose_name="Tipo de Asentamiento")

    class Meta:
        verbose_name = "Tipo de Asentamiento"
        verbose_name_plural = "Tipos de Asentamiento"
        ordering = ['name']

    def __str__(self):
        return self.name


class Settlement(models.Model):
    """(Asentamientos) Ej: Ciudad Satélite"""
    name = models.CharField(
        max_length=150, verbose_name="Nombre del Asentamiento")
    settlement_type = models.ForeignKey(
        SettlementType, on_delete=models.PROTECT, verbose_name="Tipo")
    zipcode = models.ForeignKey(Zipcode, on_delete=models.PROTECT,
                                related_name="settlements", verbose_name="Código Postal")
    # Opcional, si un asentamiento pertenece a una ciudad específica
    city = models.ForeignKey(City, on_delete=models.PROTECT,
                             related_name="settlements", null=True, blank=True, verbose_name="Ciudad")

    class Meta:
        verbose_name = "Asentamiento"
        verbose_name_plural = "Asentamientos"
        ordering = ['zipcode__code', 'name']

    def __str__(self):
        return f'{self.name} ({self.settlement_type.name}), {self.zipcode.code}'

# --- Modelo Final: La Libreta de Direcciones del Usuario ---


class Direccion(models.Model):
    """
    (Direcciones) La dirección específica y completa del usuario en su "libreta de direcciones".
    Combina el catálogo normalizado (Asentamiento) con los datos de calle.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="addresses",
        verbose_name="Usuario"
    )

    # --- Datos Normalizados ---
    settlement = models.ForeignKey(
        Settlement,
        on_delete=models.PROTECT,  # No borrar asentamientos si una dirección los usa
        related_name="addresses",
        verbose_name="Asentamiento"
    )

    # --- Datos Específicos de la Calle ---
    street = models.CharField(max_length=255, verbose_name="Calle")
    exterior_number = models.CharField(
        max_length=50, verbose_name="Número Exterior")
    interior_number = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Número Interior (Opcional)")

    # --- Datos de Contacto y Envío ---
    contact_name = models.CharField(
        max_length=255, verbose_name="Nombre de quien recibe")
    contact_phone = models.CharField(
        max_length=20, verbose_name="Teléfono de contacto")
    references = models.TextField(
        blank=True, null=True, verbose_name="Referencias Adicionales")

    is_default_shipping = models.BooleanField(
        default=False, verbose_name="Dirección de envío predeterminada")
    is_default_billing = models.BooleanField(
        default=False, verbose_name="Dirección de facturación predeterminada")

    class Meta:
        verbose_name = "Dirección"
        verbose_name_plural = "Direcciones"

    def __str__(self):
        return f'Dirección de {self.user.username} - {self.street} {self.exterior_number}'

    def get_full_address_string(self):
        """Devuelve una cadena con la dirección formateada."""
        sett = self.settlement
        zipcode = sett.zipcode
        municipality = zipcode.municipality
        state = municipality.state
        country = state.country

        interior = f', Int. {self.interior_number}' if self.interior_number else ''

        return (
            f'{self.street} {self.exterior_number}{interior}, '
            f'{sett.settlement_type.name} {sett.name}, '
            f'{municipality.name}, {state.name}, C.P. {zipcode.code}, {country.name}'
        )
