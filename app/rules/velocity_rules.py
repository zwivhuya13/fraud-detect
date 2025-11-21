from typing import Dict, Any
from app.rules.base import FraudRule
from app.models.transaction import Transaction
from app.core.config import get_settings

settings = get_settings()


class MultipleFailedTransactionsRule(FraudRule):
    """Detects multiple failed transactions followed by success."""

    def __init__(self):
        super().__init__(
            name="multiple_failed_then_success",
            description="Multiple failed transactions followed by success",
            max_risk_score=25.0
        )
        self.failure_threshold = settings.MAX_FAILED_TRANSACTIONS

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if there were multiple failed transactions before this one.

        Context should include:
        - recent_failed_count: Number of recent failed transactions
        - current_transaction_status: Status of current transaction
        """
        recent_failed = context.get("recent_failed_transactions", 0)

        if recent_failed < self.failure_threshold:
            return self.get_result(False, 0, {"recent_failed": recent_failed})

        # Calculate risk based on number of failures
        if recent_failed >= 10:
            risk_score = 25.0
        elif recent_failed >= 7:
            risk_score = 20.0
        elif recent_failed >= 5:
            risk_score = 15.0
        else:
            risk_score = 10.0

        return self.get_result(
            True,
            risk_score,
            {
                "recent_failed_transactions": recent_failed,
                "threshold": self.failure_threshold,
                "message": f"{recent_failed} failed transactions detected before this attempt"
            }
        )


class ThresholdEvasionRule(FraudRule):
    """Detects repeated transactions just below a monitoring threshold."""

    def __init__(self):
        super().__init__(
            name="threshold_evasion",
            description="Repeated transactions just below threshold (structuring)",
            max_risk_score=30.0
        )
        self.evasion_threshold = settings.THRESHOLD_EVASION_AMOUNT
        self.tolerance = 0.10  # 10% tolerance below threshold

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check for structuring - repeated transactions just below threshold.

        Context should include:
        - recent_near_threshold_count: Count of recent transactions near threshold
        - recent_transactions: List of recent transaction amounts
        """
        # Check if current transaction is near threshold
        lower_bound = self.evasion_threshold * (1 - self.tolerance)
        is_near_threshold = lower_bound <= transaction.amount <= self.evasion_threshold

        if not is_near_threshold:
            return self.get_result(False, 0, {"amount": transaction.amount})

        # Check for pattern of similar transactions
        recent_near_threshold = context.get("recent_near_threshold_count", 0)

        if recent_near_threshold >= 3:
            # Multiple transactions near threshold = high risk
            risk_score = 30.0
        elif recent_near_threshold >= 2:
            # Pattern emerging
            risk_score = 20.0
        elif recent_near_threshold >= 1:
            # Second occurrence
            risk_score = 10.0
        else:
            # First occurrence - flag but low risk
            return self.get_result(
                True,
                5.0,
                {
                    "amount": transaction.amount,
                    "threshold": self.evasion_threshold,
                    "message": f"Transaction just below threshold: R{transaction.amount:.2f}"
                }
            )

        return self.get_result(
            True,
            risk_score,
            {
                "amount": transaction.amount,
                "threshold": self.evasion_threshold,
                "recent_near_threshold_count": recent_near_threshold + 1,
                "message": f"Possible structuring: {recent_near_threshold + 1} transactions near R{self.evasion_threshold:.2f} threshold"
            }
        )
