import pytest
from app.models.transaction import Transaction
from app.rules.behavioral_rules import HighTransactionAmountRule, UnusualLoginTimeRule
from app.rules.geographic_rules import HighRiskCountryRule, ProxyVPNTorRule
from app.rules.payment_rules import VirtualCardHighValueRule, HighRiskMerchantRule
from app.rules.user_profile_rules import NewAccountHighValueRule, FrequentPasswordResetRule
from app.rules.velocity_rules import MultipleFailedTransactionsRule, ThresholdEvasionRule
from app.services.fraud_detection import FraudDetectionEngine
from datetime import datetime


def test_high_transaction_amount_rule():
    """Test high transaction amount detection."""
    rule = HighTransactionAmountRule()
    transaction = Transaction(
        id="test1",
        user_id="user1",
        amount=5000.0,
        payment_method="card",
        transaction_time=datetime.utcnow()
    )
    context = {"user_average_transaction": 500.0}

    result = rule.evaluate(transaction, context)

    assert result["triggered"] is True
    assert result["risk_score"] == 20.0  # 10x average
    assert "ratio" in result["details"]


def test_unusual_login_time_rule():
    """Test unusual login time detection."""
    rule = UnusualLoginTimeRule()
    transaction = Transaction(
        id="test2",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        local_hour=3  # 3 AM - suspicious
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 15.0


def test_high_risk_country_rule():
    """Test high-risk country detection."""
    rule = HighRiskCountryRule()
    transaction = Transaction(
        id="test3",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        country_code="NG"  # Nigeria
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 20.0


def test_tor_usage_rule():
    """Test TOR usage detection."""
    rule = ProxyVPNTorRule()
    transaction = Transaction(
        id="test4",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        uses_tor=True
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 25.0  # TOR is highest risk


def test_vpn_usage_rule():
    """Test VPN usage detection."""
    rule = ProxyVPNTorRule()
    transaction = Transaction(
        id="test5",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        uses_vpn=True
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 15.0


def test_virtual_card_high_value_rule():
    """Test virtual card high-value detection."""
    rule = VirtualCardHighValueRule()
    transaction = Transaction(
        id="test6",
        user_id="user1",
        amount=6000.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        is_virtual_card=True
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 20.0


def test_high_risk_merchant_rule():
    """Test high-risk merchant detection."""
    rule = HighRiskMerchantRule()
    transaction = Transaction(
        id="test7",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        merchant_category_code="7995"  # Gambling
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 15.0


def test_new_account_high_value_rule():
    """Test new account high-value detection."""
    rule = NewAccountHighValueRule()
    transaction = Transaction(
        id="test8",
        user_id="user1",
        amount=5000.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        account_age_days=10  # New account
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 25.0


def test_frequent_password_reset_rule():
    """Test frequent password reset detection."""
    rule = FrequentPasswordResetRule()
    transaction = Transaction(
        id="test9",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        recent_password_resets=3,
        recent_failed_logins=6
    )

    result = rule.evaluate(transaction, {})

    assert result["triggered"] is True
    assert result["risk_score"] == 20.0


def test_multiple_failed_transactions_rule():
    """Test multiple failed transactions detection."""
    rule = MultipleFailedTransactionsRule()
    transaction = Transaction(
        id="test10",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow()
    )
    context = {"recent_failed_transactions": 5}

    result = rule.evaluate(transaction, context)

    assert result["triggered"] is True
    assert result["risk_score"] == 15.0


def test_threshold_evasion_rule():
    """Test threshold evasion detection."""
    rule = ThresholdEvasionRule()
    transaction = Transaction(
        id="test11",
        user_id="user1",
        amount=999.50,  # Just below 1000 threshold
        payment_method="card",
        transaction_time=datetime.utcnow()
    )
    context = {"recent_near_threshold_count": 2}

    result = rule.evaluate(transaction, context)

    assert result["triggered"] is True
    assert result["risk_score"] > 0


def test_fraud_detection_engine():
    """Test fraud detection engine integration."""
    engine = FraudDetectionEngine()

    # Clean transaction
    clean_transaction = Transaction(
        id="test12",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        country_code="ZA",
        local_hour=14
    )
    context = {"user_average_transaction": 100.0}

    score, risk_level, rules, is_fraud = engine.evaluate_transaction(clean_transaction, context)

    assert score >= 0
    assert score <= 100
    assert risk_level is not None

    # Risky transaction
    risky_transaction = Transaction(
        id="test13",
        user_id="user1",
        amount=10000.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        country_code="NG",
        uses_tor=True,
        local_hour=3,
        account_age_days=5,
        is_virtual_card=True
    )

    score, risk_level, rules, is_fraud = engine.evaluate_transaction(risky_transaction, context)

    assert score > 50.0  # Should have high score
    assert len(rules) > 0  # Should trigger multiple rules
    assert is_fraud is True  # Should be flagged as fraud


def test_rules_not_triggered():
    """Test that clean transactions don't trigger rules."""
    transaction = Transaction(
        id="test14",
        user_id="user1",
        amount=100.0,
        payment_method="card",
        transaction_time=datetime.utcnow(),
        country_code="ZA",
        local_hour=14,
        account_age_days=365,
        recent_password_resets=0,
        recent_failed_logins=0,
        uses_proxy=False,
        uses_vpn=False,
        uses_tor=False,
        is_virtual_card=False
    )
    context = {
        "user_average_transaction": 100.0,
        "recent_failed_transactions": 0,
        "recent_near_threshold_count": 0
    }

    engine = FraudDetectionEngine()
    score, risk_level, rules, is_fraud = engine.evaluate_transaction(transaction, context)

    assert score == 0.0
    assert len(rules) == 0
    assert is_fraud is False
