from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'variant', 'product_name', 'variant_name',
                  'sku', 'quantity', 'price_at_purchase', 'total_price']
        read_only_fields = ['order']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(
        source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_number', 'user', 'status', 'status_display',
                  'items_total', 'shipping_cost', 'grand_total',
                  'contact_email', 'contact_phone',
                  'shipping_contact_name', 'shipping_street',
                  'shipping_exterior_number', 'shipping_interior_number',
                  'shipping_references', 'shipping_settlement',
                  'shipping_zipcode', 'shipping_municipality',
                  'shipping_state', 'shipping_country',
                  'tracking_number', 'carrier', 'items',
                  'created_at', 'updated_at']
        read_only_fields = ['order_number', 'created_at', 'updated_at']
