# Fraud Detection System - Quick Start Guide

## Overview

Production-ready fraud detection system built with FastAPI and PostgreSQL, featuring a rules-based engine that evaluates transactions in real-time and provides comprehensive audit trails.

## Architecture

### Technology Stack
- **Backend**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 15
- **Authentication**: JWT tokens with bcrypt password hashing
- **Deployment**: Docker + Docker Compose
- **API Documentation**: OpenAPI/Swagger

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                    │
├─────────────────────────────────────────────────────────────┤
│  API Layer          │  Service Layer    │  Data Layer       │
│  - Auth endpoints   │  - Transaction    │  - PostgreSQL     │
│  - Transaction API  │    processing     │  - SQLAlchemy ORM │
│  - Audit API        │  - Fraud engine   │  - Models         │
│  - Rules API        │  - Audit service  │                   │
└─────────────────────────────────────────────────────────────┘
```

### Core Architecture

#### 1. **Fraud Detection Engine** (`app/services/fraud_detection.py`)
- **Rules-based system** with 10 configurable rules
- **Scoring mechanism**: Each rule contributes 0-25 points (total max: 100)
- **Risk levels**: Low (0-30), Medium (30-50), High (50-80), Critical (80-100)
- **Status mapping**: Low → Approved, Medium/High → Flagged, Critical → Blocked

**Key Rules**:
- High transaction amounts vs user average
- Unusual transaction times (2-4 AM)
- High-risk countries/merchants
- VPN/Proxy/TOR usage detection
- Virtual card high-value purchases
- New account behavior patterns
- Velocity checking (rapid transactions)

#### 2. **Transaction Processing Flow**
```
1. Client submits transaction → API endpoint
2. JWT authentication validates user
3. Transaction service creates record
4. Fraud engine evaluates against all rules
5. Risk score calculated and status determined
6. Transaction saved to database
7. Audit log created for compliance
8. Response returned (fraud analysis only)
```

#### 3. **Data Models**

**Transaction Model**:
- User/transaction details (amount, merchant, payment method)
- Geographic data (country, IP, proxy/VPN detection)
- Account context (age, failed logins, password resets)
- Fraud results (score, risk level, status, triggered rules)
- Timestamps: `transaction_time`, `created_at`, `fraud_check_completed_at`

**Audit Log Model**:
- Complete event trail (fraud checks, status changes)
- Decision tracking (score, risk level, triggered rules)
- Accountability (performed by, IP address, timestamp)
- Metadata (transaction details, reasoning)

#### 4. **API Design Principles**
- **RESTful**: GET for queries, POST for creation
- **Streamlined responses**: POST returns only fraud analysis, GET returns full details
- **Query flexibility**: Filter by user, status, risk, amount, date range
- **Authentication**: JWT bearer tokens on all protected endpoints

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Git

### Installation & Running

```bash
# Clone repository
git clone <repository-url>
cd capitec-project

# Start all services
docker compose up -d --build

# Verify health
curl http://localhost:8000/health
```

**Services Available**:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432
- pgAdmin: http://localhost:5050 (admin@admin.com / admin)

---

## API Usage Examples

### 1. Authentication
```bash
# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "secure123"}'

# Login (get token)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "secure123"}'
```

### 2. Process Transaction
```bash
curl -X POST http://localhost:8000/api/v1/transactions/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "customer_123",
    "amount": 15000,
    "merchant_name": "Online Store",
    "merchant_category_code": "5411",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "41.12.34.56",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 365,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2025-01-15T14:30:00"
  }'
```

**Response** (fraud analysis only):
```json
{
  "id": "abc-123",
  "fraud_score": 25.0,
  "risk_level": "low",
  "status": "approved",
  "is_fraudulent": false,
  "triggered_rules": [],
  "fraud_check_completed_at": "2025-01-15T14:30:00.123"
}
```

### 3. Query Transactions
```bash
# Filter by user and risk level
curl "http://localhost:8000/api/v1/transactions/?user_id=customer_123&risk_level=high" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Query parameters available:
# - user_id, status, risk_level, is_fraudulent
# - min_amount, max_amount
# - start_date, end_date
# - limit (max 1000), offset
```

### 4. View Audit Trail
```bash
# Get transaction audit history
curl http://localhost:8000/api/v1/audit/transaction/{transaction_id} \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get user audit history
curl "http://localhost:8000/api/v1/audit/user/{user_id}?limit=50" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. Get Fraud Detection Rules
```bash
# View all active rules and configuration
curl http://localhost:8000/api/v1/rules/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Project Structure

```
capitec-project/
├── app/
│   ├── api/endpoints/          # API route handlers
│   │   ├── auth.py             # Authentication
│   │   ├── transactions.py     # Transaction processing
│   │   ├── audit.py            # Audit trail
│   │   └── rules.py            # Rules info
│   ├── models/                 # SQLAlchemy models
│   │   ├── transaction.py      # Transaction schema
│   │   ├── audit_log.py        # Audit schema
│   │   └── user.py             # User schema
│   ├── schemas/                # Pydantic schemas (validation)
│   ├── services/               # Business logic
│   │   ├── fraud_detection.py  # Rules engine
│   │   ├── transaction_service.py
│   │   └── audit_service.py
│   ├── rules/                  # Individual fraud rules
│   │   ├── amount_rules.py
│   │   ├── behavioral_rules.py
│   │   ├── geographic_rules.py
│   │   └── velocity_rules.py
│   ├── core/                   # Core utilities
│   │   ├── security.py         # Auth/JWT
│   │   ├── database.py         # DB connection
│   │   └── config.py           # Settings
│   └── main.py                 # Application entry
├── docker-compose.yml          # Service orchestration
├── Dockerfile                  # Container definition
├── requirements.txt            # Python dependencies
└── README.md                   # Full documentation
```

---

## Testing

```bash
# Run tests in container
docker compose exec api pytest app/tests/ -v

# View test coverage
docker compose exec api pytest app/tests/ --cov=app --cov-report=html
```

---

## Database Access

### Using psql (Direct)
```bash
docker compose exec postgres psql -U frauduser -d frauddb

# Example queries
SELECT COUNT(*) FROM transactions;
SELECT * FROM transactions WHERE is_fraudulent = true;
SELECT * FROM audit_logs ORDER BY audit_timestamp DESC LIMIT 10;
```

### Using pgAdmin (GUI)
1. Open http://localhost:5050
2. Login: admin@admin.com / admin
3. Add server:
   - Host: `postgres`
   - Port: `5432`
   - Database: `frauddb`
   - User: `frauduser`
   - Password: `fraudpass`

---

## Monitoring & Maintenance

```bash
# View logs
docker compose logs api -f
docker compose logs postgres --tail 100

# Check container status
docker compose ps

# Restart services
docker compose restart api

# Stop all services
docker compose down

# Stop and remove all data
docker compose down -v
```

---

## Future Enhancements

1. **Machine Learning Integration**: Add ML model for pattern recognition
2. **Rate Limiting**: Implement request throttling per user
3. **Caching**: Redis for frequently accessed data
4. **Message Queue**: Async processing for high volume
5. **Metrics**: Realtime observability (e.g. Datadog, Prometheus, Grafana)
6. **API Versioning**: Support multiple API versions
7. **WebSocket**: Real-time fraud alerts

---

**Contact**: Zwivhuya
**Date**: 2025-11-21
