from rest_framework import serializers
from .models import Category, ProductOption, ProductOptionValue, Product, Variant


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description',
                  'parent', 'created_at', 'updated_at']
        read_only_fields = ['slug', 'created_at', 'updated_at']


class ProductOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductOption
        fields = ['id', 'name']


class ProductOptionValueSerializer(serializers.ModelSerializer):
    option_name = serializers.CharField(source='option.name', read_only=True)

    class Meta:
        model = ProductOptionValue
        fields = ['id', 'option', 'option_name', 'value']


class VariantSerializer(serializers.ModelSerializer):
    option_values = ProductOptionValueSerializer(many=True, read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Variant
        fields = ['id', 'product', 'product_name', 'sku', 'name', 'price',
                  'stock', 'option_values', 'is_active']


class ProductSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True, read_only=True)
    category_name = serializers.CharField(
        source='category.name', read_only=True)
    options = ProductOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'category', 'category_name', 'name', 'slug', 'description',
                  'options', 'variants', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['slug', 'created_at', 'updated_at']
