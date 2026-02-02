"""
Loan models.
"""
from django.db import models
from datetime import date

from customers.models import Customer


class Loan(models.Model):
    """
    Loan model storing loan information and repayment details.
    """
    loan_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='loans',
        to_field='customer_id'
    )
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    tenure = models.IntegerField(help_text="Tenure in months")
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    monthly_repayment = models.DecimalField(max_digits=12, decimal_places=2)
    emis_paid_on_time = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        db_table = 'loans'
        ordering = ['loan_id']

    def __str__(self):
        return f"Loan {self.loan_id} - Customer {self.customer_id}"

    @property
    def is_active(self):
        """Check if loan is currently active (not yet ended)."""
        return self.end_date >= date.today()

    @property
    def total_emis(self):
        """Total number of EMIs for this loan."""
        return self.tenure

    @property
    def emis_paid(self):
        """
        Estimate EMIs paid based on months elapsed since start.
        Capped at tenure.
        """
        today = date.today()
        if today < self.start_date:
            return 0
        
        months_elapsed = (today.year - self.start_date.year) * 12 + (today.month - self.start_date.month)
        return min(months_elapsed, self.tenure)

    @property
    def repayments_left(self):
        """Number of EMIs remaining."""
        return max(0, self.tenure - self.emis_paid)
