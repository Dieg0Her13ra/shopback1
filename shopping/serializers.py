from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import VariantSerializer


class CartItemSerializer(serializers.ModelSerializer):
    variant = VariantSerializer(read_only=True)
    variant_id = serializers.PrimaryKeyRelatedField(
        queryset=__import__('products.models', fromlist=[
                            'Variant']).Variant.objects.all(),
        source='variant',
        write_only=True
    )
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'cart', 'variant', 'variant_id', 'quantity',
                  'total_price', 'added_at']
        read_only_fields = ['cart', 'added_at']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    total_cost = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = Cart
        fields = ['id', 'uuid', 'user', 'items', 'total_items',
                  'total_cost', 'created_at', 'updated_at']
        read_only_fields = ['id', 'uuid', 'user', 'created_at', 'updated_at']
