"""
Loan API views.
"""
from datetime import date
from dateutil.relativedelta import relativedelta

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from customers.models import Customer
from .models import Loan
from .serializers import (
    LoanEligibilityRequestSerializer,
    LoanEligibilityResponseSerializer,
    CreateLoanRequestSerializer,
    CreateLoanResponseSerializer,
    LoanDetailSerializer,
    LoanListItemSerializer,
)
from .services import check_loan_eligibility
from .utils import calculate_monthly_installment


@api_view(['POST'])
def check_eligibility(request):
    """
    Check loan eligibility based on credit score.
    
    Considers:
    - Past loans paid on time
    - Number of loans taken in past
    - Loan activity in current year
    - Loan approved volume
    - Current loans vs approved limit
    - EMI to salary ratio
    """
    serializer = LoanEligibilityRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    
    # Get customer
    try:
        customer = Customer.objects.get(customer_id=validated_data['customer_id'])
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check eligibility
    result = check_loan_eligibility(
        customer=customer,
        loan_amount=validated_data['loan_amount'],
        interest_rate=validated_data['interest_rate'],
        tenure=validated_data['tenure']
    )
    
    response_serializer = LoanEligibilityResponseSerializer(data=result)
    response_serializer.is_valid()
    
    return Response(response_serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def create_loan(request):
    """
    Process a new loan based on eligibility.
    
    Creates the loan if approved, returns appropriate message otherwise.
    """
    serializer = CreateLoanRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    validated_data = serializer.validated_data
    
    # Get customer
    try:
        customer = Customer.objects.get(customer_id=validated_data['customer_id'])
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check eligibility
    eligibility = check_loan_eligibility(
        customer=customer,
        loan_amount=validated_data['loan_amount'],
        interest_rate=validated_data['interest_rate'],
        tenure=validated_data['tenure']
    )
    
    if not eligibility['approval']:
        # Loan not approved
        response_data = {
            'loan_id': None,
            'customer_id': customer.customer_id,
            'loan_approved': False,
            'message': eligibility.get('message', 'Loan not approved'),
            'monthly_installment': eligibility['monthly_installment']
        }
        return Response(response_data, status=status.HTTP_200_OK)
    
    # Create the loan
    today = date.today()
    tenure_months = validated_data['tenure']
    end_date = today + relativedelta(months=tenure_months)
    
    # Use corrected interest rate if applicable
    final_rate = eligibility['corrected_interest_rate']
    monthly_emi = calculate_monthly_installment(
        validated_data['loan_amount'],
        final_rate,
        tenure_months
    )
    
    loan = Loan.objects.create(
        customer=customer,
        loan_amount=validated_data['loan_amount'],
        tenure=tenure_months,
        interest_rate=final_rate,
        monthly_repayment=monthly_emi,
        emis_paid_on_time=0,
        start_date=today,
        end_date=end_date
    )
    
    response_data = {
        'loan_id': loan.loan_id,
        'customer_id': customer.customer_id,
        'loan_approved': True,
        'message': None,
        'monthly_installment': monthly_emi
    }
    
    return Response(response_data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def view_loan(request, loan_id):
    """
    View loan details and customer details.
    """
    try:
        loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = LoanDetailSerializer(loan)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def view_loans_by_customer(request, customer_id):
    """
    View all current loan details by customer ID.
    
    Returns only active loans (end_date >= today).
    """
    # Check if customer exists
    try:
        customer = Customer.objects.get(customer_id=customer_id)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get active loans
    today = date.today()
    active_loans = Loan.objects.filter(
        customer=customer,
        end_date__gte=today
    )
    
    serializer = LoanListItemSerializer(active_loans, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
