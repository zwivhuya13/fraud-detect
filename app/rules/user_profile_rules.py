from typing import Dict, Any
from app.rules.base import FraudRule
from app.models.transaction import Transaction
from app.core.config import get_settings

settings = get_settings()


class NewAccountHighValueRule(FraudRule):
    """Detects high-value transactions from new accounts."""

    def __init__(self):
        super().__init__(
            name="new_account_high_value",
            description="New account with high-value transaction",
            max_risk_score=25.0
        )
        self.new_account_threshold_days = settings.NEW_ACCOUNT_DAYS
        self.high_value_threshold = 3000.0  # ZAR

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if new account is making high-value transactions."""
        if transaction.account_age_days is None:
            return self.get_result(False, 0, {"reason": "Account age not available"})

        if transaction.account_age_days > self.new_account_threshold_days:
            return self.get_result(False, 0, {"account_age_days": transaction.account_age_days})

        # New account detected
        if transaction.amount >= self.high_value_threshold:
            # Very high risk: new account + large transaction
            risk_score = 25.0
            message = f"New account ({transaction.account_age_days} days) with high-value transaction: R{transaction.amount:.2f}"
        elif transaction.amount >= self.high_value_threshold / 2:
            # Medium risk: new account + moderate transaction
            risk_score = 15.0
            message = f"New account ({transaction.account_age_days} days) with moderate transaction: R{transaction.amount:.2f}"
        else:
            return self.get_result(False, 0, {"account_age_days": transaction.account_age_days})

        return self.get_result(
            True,
            risk_score,
            {
                "account_age_days": transaction.account_age_days,
                "amount": transaction.amount,
                "threshold": self.high_value_threshold,
                "message": message
            }
        )


class FrequentPasswordResetRule(FraudRule):
    """Detects accounts with frequent password resets or failed logins."""

    def __init__(self):
        super().__init__(
            name="frequent_password_reset",
            description="Frequent password resets or failed login attempts",
            max_risk_score=20.0
        )
        self.password_reset_threshold = 2
        self.failed_login_threshold = 5

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check for suspicious account activity patterns."""
        issues = []
        risk_score = 0

        if transaction.recent_password_resets >= self.password_reset_threshold:
            issues.append(f"{transaction.recent_password_resets} password resets")
            risk_score += 12.0

        if transaction.recent_failed_logins >= self.failed_login_threshold:
            issues.append(f"{transaction.recent_failed_logins} failed logins")
            risk_score += 8.0

        if issues:
            return self.get_result(
                True,
                min(risk_score, self.max_risk_score),
                {
                    "password_resets": transaction.recent_password_resets,
                    "failed_logins": transaction.recent_failed_logins,
                    "issues": issues,
                    "message": f"Account security concerns: {', '.join(issues)}"
                }
            )

        return self.get_result(False, 0, {})
