from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, ProductOption, ProductOptionValue, Product, Variant
from .serializers import (CategorySerializer, ProductOptionSerializer,
                          ProductOptionValueSerializer, ProductSerializer, VariantSerializer)


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing product categories.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']


class ProductOptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing product options (e.g., Color, Size).
    """
    queryset = ProductOption.objects.all()
    serializer_class = ProductOptionSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']


class ProductOptionValueViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing product option values.
    """
    queryset = ProductOptionValue.objects.select_related('option').all()
    serializer_class = ProductOptionValueSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['option']
    search_fields = ['value']


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing products.
    """
    queryset = Product.objects.select_related('category').prefetch_related(
        'options', 'variants', 'variants__option_values'
    ).all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    lookup_field = 'slug'


class VariantViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing product variants.
    """
    queryset = Variant.objects.select_related('product').prefetch_related(
        'option_values', 'option_values__option'
    ).all()
    serializer_class = VariantSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['product', 'is_active']
    search_fields = ['sku', 'name']
    ordering_fields = ['price', 'stock']
