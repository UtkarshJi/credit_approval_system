"""
Customer models.
"""
from django.db import models


class Customer(models.Model):
    """
    Customer model storing customer information and credit limits.
    """
    customer_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.IntegerField(null=True, blank=True)
    phone_number = models.BigIntegerField(unique=True)
    monthly_salary = models.IntegerField()
    approved_limit = models.IntegerField()

    class Meta:
        db_table = 'customers'
        ordering = ['customer_id']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.customer_id})"

    @property
    def full_name(self):
        """Return the full name of the customer."""
        return f"{self.first_name} {self.last_name}"

    @property
    def current_debt(self):
        """
        Calculate current debt from active loans.
        Current debt = sum of (remaining EMIs * monthly_repayment) for active loans.
        """
        from loans.models import Loan
        from django.utils import timezone
        from datetime import date

        today = date.today()
        active_loans = Loan.objects.filter(
            customer=self,
            end_date__gte=today
        )
        
        total_debt = 0
        for loan in active_loans:
            # Calculate remaining EMIs
            remaining_emis = loan.repayments_left
            total_debt += remaining_emis * float(loan.monthly_repayment)
        
        return total_debt
