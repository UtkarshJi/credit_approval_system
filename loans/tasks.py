"""
Celery tasks for loan data ingestion.
"""
import os
from celery import shared_task
from django.conf import settings

import pandas as pd


@shared_task
def ingest_loan_data():
    """
    Ingest loan data from Excel file into the database.
    
    Reads loan_data.xlsx and creates Loan records.
    Associates loans with existing customers.
    """
    from customers.models import Customer
    from loans.models import Loan
    
    # Path to data file
    data_file = os.path.join(settings.DATA_DIR, 'loan_data.xlsx')
    
    if not os.path.exists(data_file):
        return {'status': 'error', 'message': f'File not found: {data_file}'}
    
    try:
        # Read Excel file
        df = pd.read_excel(data_file)
        
        # Normalize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        # Build customer lookup
        customer_ids = set(Customer.objects.values_list('customer_id', flat=True))
        
        loans_created = 0
        loans_updated = 0
        loans_skipped = 0
        
        for _, row in df.iterrows():
            customer_id = int(row['customer_id'])
            loan_id = int(row['loan_id'])
            
            # Skip if customer doesn't exist
            if customer_id not in customer_ids:
                loans_skipped += 1
                continue
            
            loan, created = Loan.objects.update_or_create(
                loan_id=loan_id,
                defaults={
                    'customer_id': customer_id,
                    'loan_amount': float(row['loan_amount']),
                    'tenure': int(row['tenure']),
                    'interest_rate': float(row['interest_rate']),
                    'monthly_repayment': float(row['monthly_payment']),
                    'emis_paid_on_time': int(row['emis_paid_on_time']),
                    'start_date': pd.to_datetime(row['date_of_approval']).date(),
                    'end_date': pd.to_datetime(row['end_date']).date(),
                }
            )
            
            if created:
                loans_created += 1
            else:
                loans_updated += 1
        
        return {
            'status': 'success',
            'loans_created': loans_created,
            'loans_updated': loans_updated,
            'loans_skipped': loans_skipped
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
