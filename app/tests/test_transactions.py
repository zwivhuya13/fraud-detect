import pytest
from fastapi import status
from datetime import datetime


def test_process_clean_transaction(client, auth_headers, sample_transaction_data):
    """Test processing a clean transaction with low fraud risk."""
    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert "id" in data
    assert data["user_id"] == sample_transaction_data["user_id"]
    assert data["amount"] == sample_transaction_data["amount"]
    assert data["currency"] == "ZAR"
    assert "fraud_score" in data
    assert "risk_level" in data
    assert "status" in data
    assert "triggered_rules" in data


def test_process_high_risk_country_transaction(client, auth_headers, sample_transaction_data):
    """Test transaction from high-risk country triggers rule."""
    sample_transaction_data["country_code"] = "NG"  # Nigeria - high risk

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "high_risk_country" for rule in data["triggered_rules"])


def test_process_tor_transaction(client, auth_headers, sample_transaction_data):
    """Test transaction using TOR triggers rule."""
    sample_transaction_data["uses_tor"] = True

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] >= 25.0  # TOR contributes 25 points
    assert any(rule["rule_name"] == "proxy_vpn_tor_usage" for rule in data["triggered_rules"])


def test_process_new_account_high_value(client, auth_headers, sample_transaction_data):
    """Test new account with high-value transaction triggers rule."""
    sample_transaction_data["account_age_days"] = 5  # New account
    sample_transaction_data["amount"] = 5000.0  # High value

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "new_account_high_value" for rule in data["triggered_rules"])


def test_process_virtual_card_high_value(client, auth_headers, sample_transaction_data):
    """Test virtual card with high-value purchase triggers rule."""
    sample_transaction_data["is_virtual_card"] = True
    sample_transaction_data["amount"] = 6000.0

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "virtual_card_high_value" for rule in data["triggered_rules"])


def test_process_unusual_time(client, auth_headers, sample_transaction_data):
    """Test transaction at unusual time triggers rule."""
    sample_transaction_data["local_hour"] = 3  # 3 AM - suspicious

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "unusual_login_time" for rule in data["triggered_rules"])


def test_process_high_risk_merchant(client, auth_headers, sample_transaction_data):
    """Test high-risk merchant category triggers rule."""
    sample_transaction_data["merchant_category_code"] = "7995"  # Gambling

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "high_risk_merchant" for rule in data["triggered_rules"])


def test_process_frequent_password_resets(client, auth_headers, sample_transaction_data):
    """Test frequent password resets trigger rule."""
    sample_transaction_data["recent_password_resets"] = 3
    sample_transaction_data["recent_failed_logins"] = 6

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    assert data["fraud_score"] > 0
    assert any(rule["rule_name"] == "frequent_password_reset" for rule in data["triggered_rules"])


def test_get_transaction(client, auth_headers, sample_transaction_data):
    """Test retrieving a transaction by ID."""
    # Create transaction
    create_response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    transaction_id = create_response.json()["id"]

    # Get transaction
    get_response = client.get(
        f"/api/v1/transactions/{transaction_id}",
        headers=auth_headers
    )
    assert get_response.status_code == status.HTTP_200_OK
    data = get_response.json()
    assert data["id"] == transaction_id


def test_get_nonexistent_transaction(client, auth_headers):
    """Test retrieving non-existent transaction returns 404."""
    response = client.get(
        "/api/v1/transactions/nonexistent-id",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_query_transactions(client, auth_headers, sample_transaction_data):
    """Test querying transactions with filters."""
    # Create multiple transactions
    for _ in range(3):
        client.post(
            "/api/v1/transactions/",
            json=sample_transaction_data,
            headers=auth_headers
        )

    # Query transactions
    query_response = client.post(
        "/api/v1/transactions/query",
        json={"user_id": sample_transaction_data["user_id"], "limit": 10, "offset": 0},
        headers=auth_headers
    )
    assert query_response.status_code == status.HTTP_200_OK
    data = query_response.json()
    assert len(data) == 3


def test_get_fraud_statistics(client, auth_headers, sample_transaction_data):
    """Test getting fraud statistics."""
    # Create a clean and a risky transaction
    client.post("/api/v1/transactions/", json=sample_transaction_data, headers=auth_headers)

    risky_data = sample_transaction_data.copy()
    risky_data["uses_tor"] = True
    risky_data["country_code"] = "NG"
    client.post("/api/v1/transactions/", json=risky_data, headers=auth_headers)

    # Get statistics
    response = client.get(
        "/api/v1/transactions/statistics/fraud",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert "total_transactions" in data
    assert "fraudulent_transactions" in data
    assert "fraud_rate" in data
    assert "average_fraud_score" in data
    assert "by_status" in data
    assert "by_risk_level" in data


def test_invalid_transaction_data(client, auth_headers):
    """Test submitting invalid transaction data."""
    invalid_data = {
        "user_id": "user123",
        "amount": -100.0,  # Negative amount - invalid
        "payment_method": "card",
        "transaction_time": datetime.utcnow().isoformat()
    }

    response = client.post(
        "/api/v1/transactions/",
        json=invalid_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_multiple_fraud_indicators(client, auth_headers, sample_transaction_data):
    """Test transaction with multiple fraud indicators gets high score."""
    sample_transaction_data.update({
        "uses_tor": True,
        "country_code": "NG",
        "account_age_days": 5,
        "amount": 8000.0,
        "local_hour": 3,
        "merchant_category_code": "7995",
        "is_virtual_card": True,
        "recent_password_resets": 3
    })

    response = client.post(
        "/api/v1/transactions/",
        json=sample_transaction_data,
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    # Should have high fraud score and multiple triggered rules
    assert data["fraud_score"] > 50.0
    assert len(data["triggered_rules"]) >= 5
    assert data["risk_level"] in ["high", "critical"]
    assert data["is_fraudulent"] is True
