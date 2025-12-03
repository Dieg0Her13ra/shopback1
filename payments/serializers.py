from rest_framework import serializers
from .models import PaymentProcessor, Payment, StoredPaymentMethod


class PaymentProcessorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentProcessor
        fields = ['id', 'name', 'slug', 'is_active']


class PaymentSerializer(serializers.ModelSerializer):
    transaction_type_display = serializers.CharField(
        source='get_transaction_type_display', read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True
    )

    class Meta:
        model = Payment
        fields = ['id', 'order', 'processor', 'processor_transaction_id',
                  'amount', 'currency', 'transaction_type', 'transaction_type_display',
                  'status', 'status_display', 'raw_response',
                  'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class StoredPaymentMethodSerializer(serializers.ModelSerializer):
    processor_name = serializers.CharField(
        source='processor.name', read_only=True)

    class Meta:
        model = StoredPaymentMethod
        fields = ['id', 'user', 'processor', 'processor_name',
                  'processor_customer_id', 'processor_payment_method_id',
                  'card_brand', 'last_four_digits', 'expire_month',
                  'expire_year', 'is_default', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
