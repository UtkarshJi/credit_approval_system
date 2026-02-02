"""
Management command to trigger data ingestion.
"""
from django.core.management.base import BaseCommand

from customers.tasks import ingest_customer_data
from loans.tasks import ingest_loan_data


class Command(BaseCommand):
    help = 'Ingest data from Excel files into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--sync',
            action='store_true',
            help='Run synchronously instead of using Celery',
        )

    def handle(self, *args, **options):
        if options['sync']:
            self.stdout.write('Running data ingestion synchronously...')
            
            # Ingest customers first
            self.stdout.write('Ingesting customer data...')
            result = ingest_customer_data()
            self.stdout.write(f'Customer ingestion result: {result}')
            
            # Then ingest loans
            self.stdout.write('Ingesting loan data...')
            result = ingest_loan_data()
            self.stdout.write(f'Loan ingestion result: {result}')
            
            self.stdout.write(self.style.SUCCESS('Data ingestion complete!'))
        else:
            self.stdout.write('Queuing data ingestion tasks...')
            
            # Queue Celery tasks
            ingest_customer_data.delay()
            ingest_loan_data.delay()
            
            self.stdout.write(self.style.SUCCESS(
                'Data ingestion tasks queued! Check Celery worker logs for progress.'
            ))
