"""
Customer API views.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Customer
from .serializers import (
    CustomerRegistrationSerializer,
    CustomerRegistrationResponseSerializer,
)


def round_to_nearest_lakh(amount):
    """Round an amount to the nearest lakh (100,000)."""
    lakh = 100000
    return round(amount / lakh) * lakh


@api_view(['POST'])
def register_customer(request):
    """
    Register a new customer.
    
    Approved limit is calculated as 36 * monthly_salary rounded to nearest lakh.
    """
    serializer = CustomerRegistrationSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    
    # Calculate approved limit: 36 * monthly_salary rounded to nearest lakh
    monthly_salary = validated_data['monthly_income']
    approved_limit = round_to_nearest_lakh(36 * monthly_salary)
    
    # Create customer
    customer = Customer.objects.create(
        first_name=validated_data['first_name'],
        last_name=validated_data['last_name'],
        age=validated_data['age'],
        phone_number=validated_data['phone_number'],
        monthly_salary=monthly_salary,
        approved_limit=approved_limit,
    )
    
    response_serializer = CustomerRegistrationResponseSerializer(customer)
    return Response(response_serializer.data, status=status.HTTP_201_CREATED)
