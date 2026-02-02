"""
Customer serializers for API endpoints.
"""
from rest_framework import serializers
from .models import Customer


class CustomerRegistrationSerializer(serializers.Serializer):
    """Serializer for customer registration request."""
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    age = serializers.IntegerField(min_value=18, max_value=120)
    monthly_income = serializers.IntegerField(min_value=0)
    phone_number = serializers.IntegerField()

    def validate_phone_number(self, value):
        """Validate that phone number is unique."""
        if Customer.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("A customer with this phone number already exists.")
        return value


class CustomerRegistrationResponseSerializer(serializers.ModelSerializer):
    """Serializer for customer registration response."""
    name = serializers.SerializerMethodField()
    monthly_income = serializers.IntegerField(source='monthly_salary')

    class Meta:
        model = Customer
        fields = ['customer_id', 'name', 'age', 'monthly_income', 'approved_limit', 'phone_number']

    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"


class CustomerDetailSerializer(serializers.ModelSerializer):
    """Serializer for customer details in loan views."""

    class Meta:
        model = Customer
        fields = ['customer_id', 'first_name', 'last_name', 'phone_number', 'age']

    def to_representation(self, instance):
        """Rename customer_id to id in response."""
        data = super().to_representation(instance)
        data['id'] = data.pop('customer_id')
        return data
