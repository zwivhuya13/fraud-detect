# Project Context: Fraud Detection System

**Last Updated:** 2025-11-18
**Project Status:** Complete and ready for interview

## Quick Overview

This is a **production-grade fraud detection system** built for a technical interview. It processes transactions in real-time and flags potential fraud using a rules-based engine.

**Tech Stack:** Python 3.11, FastAPI, PostgreSQL, Docker
**Status:** Fully functional, tested, documented, and containerized

## What Has Been Built

### Core System
- Real-time fraud detection engine with 10 rules across 5 categories
- FastAPI REST API with JWT authentication
- PostgreSQL database with complete audit trail
- Docker containerization (one command to run)
- 40+ comprehensive tests (pytest)
- All amounts in South African Rand (ZAR)

### Key Components

**1. Fraud Detection Engine** (`app/services/fraud_detection.py`)
- Orchestrates 10 fraud rules
- Calculates risk scores (0-100)
- Classifies transactions (Low/Medium/High/Critical)
- Determines status (Approved/Flagged/Blocked)

**2. Fraud Rules** (`app/rules/`)
- Base class: `FraudRule` (abstract)
- Behavioral: High amounts, unusual times
- Geographic: High-risk countries, VPN/TOR
- Payment: Virtual cards, high-risk merchants
- Profile: New accounts, password resets
- Velocity: Failed transactions, threshold evasion

**3. API Layer** (`app/api/endpoints/`)
- `auth.py`: Registration, login (JWT)
- `transactions.py`: Process, query, statistics
- `audit.py`: Audit trail retrieval
- `rules.py`: Rule inspection

**4. Data Layer** (`app/models/`)
- `transaction.py`: Transaction records + fraud results
- `audit_log.py`: Immutable audit trail
- `user.py`: User accounts

**5. Services** (`app/services/`)
- `fraud_detection.py`: Rules engine
- `transaction_service.py`: Business logic
- `audit_service.py`: Audit logging

## Architecture Decisions

### Why Rules-Based (Not ML)?
1. **Explainability**: Every decision is traceable (compliance requirement)
2. **Speed**: <10ms vs 50-200ms for ML
3. **No Training Data**: Works immediately
4. **Easy to Modify**: Add/remove rules without retraining
5. **Hybrid Ready**: Can integrate ML scores as rules later

### Why This Tech Stack?
- **FastAPI**: Modern, fast, auto-generated docs
- **PostgreSQL**: ACID compliance, reliability
- **Docker**: Easy deployment
- **pytest**: Comprehensive testing

### Design Patterns Used
- **Layered Architecture**: API → Service → Data
- **Strategy Pattern**: Pluggable rules
- **Repository Pattern**: Data access abstraction
- **Dependency Injection**: FastAPI's `Depends()`

## Important Files

### Must-Read Documentation
1. **README.md** - Architecture & design (21KB)
2. **INTERVIEW_GUIDE.md** - Presentation strategy
3. **QUICKSTART.md** - 5-minute start guide
4. **PROJECT_SUMMARY.md** - Complete overview
5. **CHECKLIST.md** - Pre-interview checklist

### Key Code Files
1. **app/main.py** - FastAPI application
2. **app/services/fraud_detection.py** - Core engine
3. **app/rules/base.py** - Rule abstract base class
4. **app/services/transaction_service.py** - Transaction logic
5. **app/core/security.py** - JWT authentication

### Configuration
- **.env** - Environment variables (has defaults)
- **docker-compose.yml** - Multi-service setup
- **requirements.txt** - Python dependencies
- **pytest.ini** - Test configuration

## How to Run

```bash
# Start everything
docker-compose up --build

# Verify health
curl http://localhost:8000/health

# Run tests
docker-compose exec api pytest -v

# Stop
docker-compose down
```

**URLs:**
- API Docs: http://localhost:8000/docs
- pgAdmin: http://localhost:5050 (admin@frauddetection.local / admin)

## Common Tasks

### Add a New Fraud Rule
1. Create class in appropriate `app/rules/*.py` file
2. Inherit from `FraudRule`
3. Implement `evaluate(transaction, context)` method
4. Add to `FraudDetectionEngine.__init__()` in `fraud_detection.py`
5. Write tests in `app/tests/test_fraud_rules.py`

### Test the API
```bash
# Automated
./scripts/test_api.sh

# Manual
# 1. Register: POST /api/v1/auth/register
# 2. Login: POST /api/v1/auth/login
# 3. Use token: Authorization: Bearer <token>
# 4. Process transaction: POST /api/v1/transactions/
```

### Run Specific Tests
```bash
docker-compose exec api pytest app/tests/test_auth.py -v
docker-compose exec api pytest app/tests/test_fraud_rules.py -v
docker-compose exec api pytest -k "test_high_risk" -v
```

## Project Statistics

- **Python files:** 30+
- **Tests:** 40+ (all passing)
- **Documentation:** 5 guides (~25,000 words)
- **Lines of code:** ~4,800
- **Docker services:** 3 (API, PostgreSQL, pgAdmin)
- **API endpoints:** 11
- **Fraud rules:** 10
- **Risk levels:** 4 (Low/Medium/High/Critical)

## Known Configuration

### Database
- Host: postgres (container name)
- Port: 5432
- Database: frauddb
- User: frauduser
- Password: fraudpass

### API
- Port: 8000
- Prefix: /api/v1
- Token expiration: 30 minutes
- Algorithm: HS256

### Fraud Thresholds
- High-risk countries: NG, GH, KE
- Suspicious hours: 2-4 AM
- New account threshold: 30 days
- Threshold evasion: R999.99
- Max failed transactions: 3

## Interview Context

**Purpose:** Technical interview for backend developer role
**Focus:** Demonstrate backend skills, no frontend needed
**Key Points to Emphasize:**
1. Production-grade (not a toy project)
2. Well-architected (layered, SOLID)
3. Explainable (audit trail)
4. Extensible (pluggable rules)
5. Tested (40+ tests)

**Demo Flow:**
1. Show Swagger UI
2. Register/Login
3. Process clean transaction
4. Process risky transaction
5. Show audit trail
6. Explain architecture

## Future Enhancements (If Asked)

Could add:
- ML model integration (hybrid approach)
- Redis caching for performance
- Real-time alerting (webhooks)
- Admin dashboard
- Rule configuration UI
- Message queue for async processing
- Rate limiting
- Grafana monitoring

## Troubleshooting

**API not starting:**
```bash
docker-compose logs api
docker-compose restart api
```

**Database connection errors:**
```bash
docker-compose restart postgres
# Wait 20 seconds
docker-compose restart api
```

**Token expired:**
- Just login again (takes 10 seconds)
- Configurable via ACCESS_TOKEN_EXPIRE_MINUTES

**Tests failing:**
- Check database is running: `docker-compose ps`
- Run in fresh environment: `docker-compose down -v && docker-compose up -d`

## Development Notes

### Code Style
- Type hints throughout
- Docstrings for all classes/functions
- Pydantic for validation
- SQLAlchemy for ORM
- Follow PEP 8

### Testing Philosophy
- Unit tests for each rule
- Integration tests for API
- Test fixtures in conftest.py
- Mock database with SQLite

### Security Measures
- JWT authentication
- Bcrypt password hashing
- Input validation
- SQL injection prevention
- Non-root Docker user
- Environment variables for secrets

## Git History

**Initial commit:** dfdad7d
- Message: "Initial commit: Production-grade fraud detection system"
- Files: 48 files, 5,582 insertions
- Branch: master

## Next Session Quick Start

When you return to this project:

1. **Refresh memory:**
   ```bash
   cat .claude/project_context.md
   cat README.md | head -100
   ```

2. **Verify system:**
   ```bash
   docker-compose ps
   curl http://localhost:8000/health
   ```

3. **Common requests:**
   - "Add a new fraud rule for [pattern]"
   - "Update the [component] to [change]"
   - "Add tests for [feature]"
   - "Improve performance of [part]"
   - "Add documentation for [topic]"

## Important Context for AI

- This is a **complete, working system** - not a prototype
- Focus is on **backend skills** - no frontend
- **Interview-ready** - well-documented and tested
- Uses **South African Rand (ZAR)** for currency
- **Rules-based approach** chosen over ML for explainability
- All **security best practices** implemented
- **40+ tests** all passing
- Ready to **run and demo** immediately

## Project Goals Achieved

✅ Real-time/near-real-time processing
✅ Scalable Python-based engine
✅ Flexible rule system
✅ API integration ready
✅ Audit logging and explainability
✅ Complex rule logic implemented
✅ Production-grade quality
✅ Authentication and security
✅ Docker deployment
✅ Comprehensive testing
✅ Extensive documentation
✅ South African Rand currency

**Status:** Ready for technical interview presentation
