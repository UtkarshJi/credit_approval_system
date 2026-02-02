"""
Loan serializers for API endpoints.
"""
from rest_framework import serializers
from .models import Loan
from customers.serializers import CustomerDetailSerializer


class LoanEligibilityRequestSerializer(serializers.Serializer):
    """Serializer for loan eligibility check request."""
    customer_id = serializers.IntegerField()
    loan_amount = serializers.FloatField(min_value=0)
    interest_rate = serializers.FloatField(min_value=0)
    tenure = serializers.IntegerField(min_value=1)


class LoanEligibilityResponseSerializer(serializers.Serializer):
    """Serializer for loan eligibility check response."""
    customer_id = serializers.IntegerField()
    approval = serializers.BooleanField()
    interest_rate = serializers.FloatField()
    corrected_interest_rate = serializers.FloatField()
    tenure = serializers.IntegerField()
    monthly_installment = serializers.FloatField()


class CreateLoanRequestSerializer(serializers.Serializer):
    """Serializer for create loan request."""
    customer_id = serializers.IntegerField()
    loan_amount = serializers.FloatField(min_value=0)
    interest_rate = serializers.FloatField(min_value=0)
    tenure = serializers.IntegerField(min_value=1)


class CreateLoanResponseSerializer(serializers.Serializer):
    """Serializer for create loan response."""
    loan_id = serializers.IntegerField(allow_null=True)
    customer_id = serializers.IntegerField()
    loan_approved = serializers.BooleanField()
    message = serializers.CharField(allow_null=True, allow_blank=True)
    monthly_installment = serializers.FloatField()


class LoanDetailSerializer(serializers.ModelSerializer):
    """Serializer for viewing loan details."""
    customer = CustomerDetailSerializer(read_only=True)
    monthly_installment = serializers.DecimalField(
        source='monthly_repayment',
        max_digits=12,
        decimal_places=2
    )

    class Meta:
        model = Loan
        fields = ['loan_id', 'customer', 'loan_amount', 'interest_rate', 'monthly_installment', 'tenure']


class LoanListItemSerializer(serializers.ModelSerializer):
    """Serializer for loan list items."""
    monthly_installment = serializers.DecimalField(
        source='monthly_repayment',
        max_digits=12,
        decimal_places=2
    )
    repayments_left = serializers.IntegerField(read_only=True)

    class Meta:
        model = Loan
        fields = ['loan_id', 'loan_amount', 'interest_rate', 'monthly_installment', 'repayments_left']
