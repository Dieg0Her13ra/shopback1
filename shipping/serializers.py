from rest_framework import serializers
from .models import (Country, State, Municipality, City, Zipcode,
                     SettlementType, Settlement, Direccion)


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['id', 'name', 'code']


class StateSerializer(serializers.ModelSerializer):
    country_name = serializers.CharField(source='country.name', read_only=True)

    class Meta:
        model = State
        fields = ['id', 'name', 'country', 'country_name']


class MunicipalitySerializer(serializers.ModelSerializer):
    state_name = serializers.CharField(source='state.name', read_only=True)

    class Meta:
        model = Municipality
        fields = ['id', 'name', 'state', 'state_name']


class CitySerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(
        source='municipality.name', read_only=True)

    class Meta:
        model = City
        fields = ['id', 'name', 'municipality', 'municipality_name']


class ZipcodeSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(
        source='municipality.name', read_only=True)

    class Meta:
        model = Zipcode
        fields = ['id', 'code', 'municipality', 'municipality_name']


class SettlementTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SettlementType
        fields = ['id', 'name']


class SettlementSerializer(serializers.ModelSerializer):
    settlement_type_name = serializers.CharField(
        source='settlement_type.name', read_only=True)
    zipcode_code = serializers.CharField(source='zipcode.code', read_only=True)
    city_name = serializers.CharField(
        source='city.name', read_only=True, allow_null=True)

    class Meta:
        model = Settlement
        fields = ['id', 'name', 'settlement_type', 'settlement_type_name',
                  'zipcode', 'zipcode_code', 'city', 'city_name']


class DireccionSerializer(serializers.ModelSerializer):
    full_address = serializers.CharField(
        source='get_full_address_string', read_only=True)
    settlement_info = SettlementSerializer(source='settlement', read_only=True)

    class Meta:
        model = Direccion
        fields = ['id', 'user', 'settlement', 'settlement_info', 'street',
                  'exterior_number', 'interior_number', 'contact_name',
                  'contact_phone', 'references', 'is_default_shipping',
                  'is_default_billing', 'full_address']
