import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.core.database import Base, get_db
from app.main import app
from app.core.security import get_password_hash
from app.models.user import User
import uuid

# Test database URL (using SQLite for testing)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    user = User(
        id=str(uuid.uuid4()),
        username="testuser",
        hashed_password=get_password_hash("testpass123")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for requests."""
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "testuser", "password": "testpass123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_transaction_data():
    """Sample transaction data for testing."""
    from datetime import datetime
    return {
        "user_id": "user123",
        "amount": 500.0,
        "merchant_name": "Test Merchant",
        "merchant_category_code": "5411",
        "payment_method": "credit_card",
        "is_virtual_card": False,
        "country_code": "ZA",
        "ip_address": "192.168.1.1",
        "uses_proxy": False,
        "uses_vpn": False,
        "uses_tor": False,
        "account_age_days": 100,
        "recent_failed_logins": 0,
        "recent_password_resets": 0,
        "transaction_time": datetime.utcnow().isoformat(),
        "local_hour": 14
    }
