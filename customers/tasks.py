"""
Celery tasks for customer data ingestion.
"""
import os
from celery import shared_task
from django.conf import settings

import pandas as pd


@shared_task
def ingest_customer_data():
    """
    Ingest customer data from Excel file into the database.
    
    Reads customer_data.xlsx and creates Customer records.
    Uses bulk_create for efficiency.
    """
    from customers.models import Customer
    
    # Path to data file
    data_file = os.path.join(settings.DATA_DIR, 'customer_data.xlsx')
    
    if not os.path.exists(data_file):
        return {'status': 'error', 'message': f'File not found: {data_file}'}
    
    try:
        # Read Excel file
        df = pd.read_excel(data_file)
        
        # Normalize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        customers_created = 0
        customers_updated = 0
        
        for _, row in df.iterrows():
            customer_id = int(row['customer_id'])
            
            customer, created = Customer.objects.update_or_create(
                customer_id=customer_id,
                defaults={
                    'first_name': str(row['first_name']).strip(),
                    'last_name': str(row['last_name']).strip(),
                    'age': int(row['age']) if pd.notna(row.get('age')) else None,
                    'phone_number': int(row['phone_number']),
                    'monthly_salary': int(row['monthly_salary']),
                    'approved_limit': int(row['approved_limit']),
                }
            )
            
            if created:
                customers_created += 1
            else:
                customers_updated += 1
        
        # Reset the sequence to avoid primary key conflicts for new registrations
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT setval('customers_customer_id_seq', (SELECT COALESCE(MAX(customer_id), 1) FROM customers));"
            )
        
        return {
            'status': 'success',
            'customers_created': customers_created,
            'customers_updated': customers_updated
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
