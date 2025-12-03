from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderItemSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing orders.
    """
    queryset = Order.objects.select_related(
        'user').prefetch_related('items').all()
    serializer_class = OrderSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['user', 'status']
    search_fields = ['order_number', 'contact_email', 'tracking_number']
    ordering_fields = ['created_at', 'grand_total']
    ordering = ['-created_at']


class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing order items (read-only).
    """
    queryset = OrderItem.objects.select_related('order', 'variant').all()
    serializer_class = OrderItemSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['order']
    search_fields = ['sku', 'product_name']
