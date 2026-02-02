"""
Utility functions for loan calculations.
"""
from decimal import Decimal


def calculate_monthly_installment(principal: float, annual_rate: float, tenure_months: int) -> float:
    """
    Calculate EMI using compound interest formula.
    
    EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
    
    where:
        P = Principal loan amount
        r = Monthly interest rate (annual_rate / 12 / 100)
        n = Tenure in months
    
    Args:
        principal: Principal loan amount
        annual_rate: Annual interest rate (percentage)
        tenure_months: Loan tenure in months
    
    Returns:
        Monthly EMI amount rounded to 2 decimal places
    """
    if tenure_months <= 0:
        return 0.0
    
    if annual_rate == 0:
        # Simple division for 0% interest
        return round(principal / tenure_months, 2)
    
    # Monthly interest rate
    r = annual_rate / 12 / 100
    n = tenure_months
    
    # EMI formula
    emi = principal * r * ((1 + r) ** n) / (((1 + r) ** n) - 1)
    
    return round(emi, 2)
