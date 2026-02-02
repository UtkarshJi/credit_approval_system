# Credit Approval System

A Django-based credit approval system with RESTful APIs for customer registration, loan eligibility checks, and loan management.

## Tech Stack

- **Backend**: Django 4.2 with Django Rest Framework
- **Database**: PostgreSQL 15
- **Background Tasks**: Celery with Redis
- **Containerization**: Docker & Docker Compose

## Quick Start

### Prerequisites
- Docker and Docker Compose installed

### Run the Application

```bash
# Clone the repository and navigate to the project
cd credit_approval_system

# Start all services with a single command
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Ingest Initial Data

After the containers are running, ingest the Excel data:

```bash
# Using Celery (async)
docker-compose exec web python manage.py ingest_data

# Or synchronously
docker-compose exec web python manage.py ingest_data --sync
```

## API Endpoints

### 1. Register Customer
**POST** `/register`

```json
{
  "first_name": "John",
  "last_name": "Doe",
  "age": 30,
  "monthly_income": 50000,
  "phone_number": 9876543210
}
```

Response:
```json
{
  "customer_id": 301,
  "name": "John Doe",
  "age": 30,
  "monthly_income": 50000,
  "approved_limit": 1800000,
  "phone_number": 9876543210
}
```

### 2. Check Loan Eligibility
**POST** `/check-eligibility`

```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 15,
  "tenure": 12
}
```

### 3. Create Loan
**POST** `/create-loan`

```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 15,
  "tenure": 12
}
```

### 4. View Loan Details
**GET** `/view-loan/{loan_id}`

### 5. View Customer's Loans
**GET** `/view-loans/{customer_id}`

## Project Structure

```
credit_approval_system/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── manage.py
├── credit_approval/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── customers/                # Customers app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── tasks.py
│   └── management/commands/
├── loans/                    # Loans app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── services.py           # Credit score logic
│   ├── tasks.py
│   └── utils.py              # EMI calculation
└── data/                     # Excel data files
    ├── customer_data.xlsx
    └── loan_data.xlsx
```

## Credit Score Calculation

The credit score (0-100) is calculated based on:
1. **Past loans paid on time** (30 points max)
2. **Number of loans taken** (20 points max)
3. **Loan activity in current year** (20 points max)
4. **Loan volume vs approved limit** (30 points max)

### Loan Approval Rules
| Credit Score | Approval Rule |
|-------------|---------------|
| > 50 | Approve at requested rate |
| 30-50 | Approve only if rate > 12% |
| 10-30 | Approve only if rate > 16% |
| < 10 | Reject |

Additional rule: Reject if total EMIs > 50% of monthly salary.

## EMI Calculation

Uses compound interest formula:
```
EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)

Where:
  P = Principal amount
  r = Monthly interest rate (annual_rate / 12 / 100)
  n = Tenure in months
```

## Development

### Run Tests
```bash
docker-compose exec web python manage.py test
```

### View Logs
```bash
docker-compose logs -f web
docker-compose logs -f celery
```

### Stop Services
```bash
docker-compose down
```

### Reset Database
```bash
docker-compose down -v
docker-compose up --build
```
