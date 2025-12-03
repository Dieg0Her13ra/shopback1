from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import PaymentProcessor, Payment, StoredPaymentMethod
from .serializers import (PaymentProcessorSerializer, PaymentSerializer,
                          StoredPaymentMethodSerializer)


class PaymentProcessorViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing payment processors (read-only).
    """
    queryset = PaymentProcessor.objects.filter(is_active=True)
    serializer_class = PaymentProcessorSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing payments.
    """
    queryset = Payment.objects.select_related('order', 'processor').all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['order', 'processor', 'status', 'transaction_type']
    search_fields = ['processor_transaction_id']
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']


class StoredPaymentMethodViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing stored payment methods.
    """
    queryset = StoredPaymentMethod.objects.select_related(
        'user', 'processor').all()
    serializer_class = StoredPaymentMethodSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'processor', 'is_default']
    ordering_fields = ['created_at']
    ordering = ['-is_default', '-created_at']
