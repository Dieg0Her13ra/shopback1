from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import (Country, State, Municipality, City, Zipcode,
                     SettlementType, Settlement, Direccion)
from .serializers import (CountrySerializer, StateSerializer, MunicipalitySerializer,
                          CitySerializer, ZipcodeSerializer, SettlementTypeSerializer,
                          SettlementSerializer, DireccionSerializer)


class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing countries (read-only).
    """
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']


class StateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing states (read-only).
    """
    queryset = State.objects.select_related('country').all()
    serializer_class = StateSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['country']
    search_fields = ['name']


class MunicipalityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing municipalities (read-only).
    """
    queryset = Municipality.objects.select_related(
        'state', 'state__country').all()
    serializer_class = MunicipalitySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['state']
    search_fields = ['name']


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing cities (read-only).
    """
    queryset = City.objects.select_related(
        'municipality', 'municipality__state').all()
    serializer_class = CitySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['municipality']
    search_fields = ['name']


class ZipcodeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing zipcodes (read-only).
    """
    queryset = Zipcode.objects.select_related(
        'municipality', 'municipality__state').all()
    serializer_class = ZipcodeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['municipality']
    search_fields = ['code']


class SettlementTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing settlement types (read-only).
    """
    queryset = SettlementType.objects.all()
    serializer_class = SettlementTypeSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']


class SettlementViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing settlements (read-only).
    """
    queryset = Settlement.objects.select_related(
        'settlement_type', 'zipcode', 'city'
    ).all()
    serializer_class = SettlementSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['zipcode', 'settlement_type', 'city']
    search_fields = ['name']


class DireccionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing user addresses.
    """
    queryset = Direccion.objects.select_related(
        'user', 'settlement', 'settlement__zipcode',
        'settlement__settlement_type'
    ).all()
    serializer_class = DireccionSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'is_default_shipping', 'is_default_billing']
    ordering_fields = ['is_default_shipping']
    ordering = ['-is_default_shipping']
