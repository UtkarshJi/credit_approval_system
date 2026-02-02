"""
Credit score and loan eligibility services.
"""
from datetime import date
from decimal import Decimal
from typing import Tuple, Optional

from customers.models import Customer
from .models import Loan


def calculate_credit_score(customer: Customer) -> int:
    """
    Calculate credit score (0-100) based on historical loan data.
    
    Components:
    1. Past loans paid on time (max 30 points)
    2. Number of loans taken in past (max 20 points)
    3. Loan activity in current year (max 20 points)
    4. Loan approved volume relative to limit (max 30 points)
    
    Special cases:
    - If sum of current loans > approved limit: return 0
    
    Returns:
        Credit score between 0 and 100
    """
    loans = Loan.objects.filter(customer=customer)
    
    if not loans.exists():
        # New customer with no loan history - give base score
        return 50
    
    today = date.today()
    current_year = today.year
    
    # Get active loans (not yet ended)
    active_loans = loans.filter(end_date__gte=today)
    
    # Calculate sum of current loan amounts
    sum_current_loans = sum(float(loan.loan_amount) for loan in active_loans)
    
    # Check if current loans exceed approved limit
    if sum_current_loans > customer.approved_limit:
        return 0
    
    score = 0
    
    # Component 1: Past loans paid on time (max 30 points)
    total_emis_expected = 0
    total_emis_on_time = 0
    
    for loan in loans:
        # For each loan, estimate expected EMIs paid so far
        if loan.start_date <= today:
            months_since_start = (today.year - loan.start_date.year) * 12 + (today.month - loan.start_date.month)
            expected_emis = min(months_since_start, loan.tenure)
            total_emis_expected += expected_emis
            total_emis_on_time += loan.emis_paid_on_time
    
    if total_emis_expected > 0:
        on_time_ratio = min(total_emis_on_time / total_emis_expected, 1.0)
        score += int(on_time_ratio * 30)
    else:
        score += 15  # Neutral score if no EMIs expected yet
    
    # Component 2: Number of loans taken (max 20 points)
    # Fewer loans relative to income = better score
    total_loans = loans.count()
    if total_loans <= 2:
        score += 20
    elif total_loans <= 5:
        score += 15
    elif total_loans <= 8:
        score += 10
    else:
        score += 5
    
    # Component 3: Loan activity in current year (max 20 points)
    # Having some activity is good, but too much in one year is risky
    current_year_loans = loans.filter(start_date__year=current_year).count()
    if current_year_loans == 0:
        # No new loans this year - moderate score
        score += 15
    elif current_year_loans <= 2:
        # Reasonable activity
        score += 20
    elif current_year_loans <= 4:
        score += 10
    else:
        # Too many loans this year
        score += 5
    
    # Component 4: Loan volume relative to approved limit (max 30 points)
    total_loan_volume = sum(float(loan.loan_amount) for loan in loans)
    if customer.approved_limit > 0:
        volume_ratio = total_loan_volume / customer.approved_limit
        if volume_ratio <= 0.3:
            score += 30
        elif volume_ratio <= 0.5:
            score += 25
        elif volume_ratio <= 0.7:
            score += 20
        elif volume_ratio <= 1.0:
            score += 15
        else:
            score += 5
    else:
        score += 15
    
    return min(score, 100)


def get_corrected_interest_rate(credit_score: int, requested_rate: float) -> Tuple[bool, float]:
    """
    Determine if loan can be approved and get corrected interest rate.
    
    Returns:
        Tuple of (can_approve, corrected_rate)
    """
    if credit_score > 50:
        # Approve at any rate
        return True, requested_rate
    elif credit_score > 30:
        # Must have rate > 12%
        if requested_rate > 12:
            return True, requested_rate
        else:
            return True, 12.0  # Correct to minimum 12%
    elif credit_score > 10:
        # Must have rate > 16%
        if requested_rate > 16:
            return True, requested_rate
        else:
            return True, 16.0  # Correct to minimum 16%
    else:
        # Don't approve
        return False, requested_rate


def check_loan_eligibility(
    customer: Customer,
    loan_amount: float,
    interest_rate: float,
    tenure: int
) -> dict:
    """
    Check loan eligibility for a customer.
    
    Args:
        customer: Customer object
        loan_amount: Requested loan amount
        interest_rate: Requested interest rate
        tenure: Loan tenure in months
    
    Returns:
        Dictionary with eligibility details
    """
    from .utils import calculate_monthly_installment
    
    # Calculate credit score
    credit_score = calculate_credit_score(customer)
    
    # Calculate requested EMI
    requested_emi = calculate_monthly_installment(loan_amount, interest_rate, tenure)
    
    # Get current total EMIs
    today = date.today()
    active_loans = Loan.objects.filter(customer=customer, end_date__gte=today)
    current_total_emi = sum(float(loan.monthly_repayment) for loan in active_loans)
    
    # Check if current EMIs + new EMI > 50% of salary
    new_total_emi = current_total_emi + requested_emi
    max_emi_allowed = customer.monthly_salary * 0.5
    
    if new_total_emi > max_emi_allowed:
        # EMI exceeds 50% of salary - reject
        return {
            'customer_id': customer.customer_id,
            'approval': False,
            'interest_rate': interest_rate,
            'corrected_interest_rate': interest_rate,
            'tenure': tenure,
            'monthly_installment': requested_emi,
            'message': 'Total EMIs exceed 50% of monthly salary'
        }
    
    # Check credit score based approval
    can_approve, corrected_rate = get_corrected_interest_rate(credit_score, interest_rate)
    
    if not can_approve:
        return {
            'customer_id': customer.customer_id,
            'approval': False,
            'interest_rate': interest_rate,
            'corrected_interest_rate': interest_rate,
            'tenure': tenure,
            'monthly_installment': requested_emi,
            'message': 'Credit score too low for loan approval'
        }
    
    # Recalculate EMI if rate was corrected
    if corrected_rate != interest_rate:
        corrected_emi = calculate_monthly_installment(loan_amount, corrected_rate, tenure)
    else:
        corrected_emi = requested_emi
    
    return {
        'customer_id': customer.customer_id,
        'approval': True,
        'interest_rate': interest_rate,
        'corrected_interest_rate': corrected_rate,
        'tenure': tenure,
        'monthly_installment': corrected_emi,
        'message': None
    }
