from typing import Dict, Any
from app.rules.base import FraudRule
from app.models.transaction import Transaction


class HighTransactionAmountRule(FraudRule):
    """Detects transactions significantly higher than user's average."""

    def __init__(self):
        super().__init__(
            name="high_transaction_amount",
            description="Transaction amount significantly higher than user average",
            max_risk_score=25.0
        )

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if transaction amount is significantly higher than user's average.

        Risk levels:
        - 2-3x average: 10 points
        - 3-5x average: 15 points
        - 5-10x average: 20 points
        - >10x average: 25 points
        """
        user_avg = context.get("user_average_transaction", 0)

        if user_avg == 0 or transaction.amount <= user_avg:
            return self.get_result(False, 0, {"user_average": user_avg})

        ratio = transaction.amount / user_avg

        if ratio >= 10:
            risk_score = 25.0
        elif ratio >= 5:
            risk_score = 20.0
        elif ratio >= 3:
            risk_score = 15.0
        elif ratio >= 2:
            risk_score = 10.0
        else:
            return self.get_result(False, 0, {"ratio": ratio, "user_average": user_avg})

        return self.get_result(
            True,
            risk_score,
            {
                "transaction_amount": transaction.amount,
                "user_average": user_avg,
                "ratio": round(ratio, 2),
                "message": f"Amount is {ratio:.1f}x higher than average"
            }
        )


class UnusualLoginTimeRule(FraudRule):
    """Detects transactions during unusual hours (2-4 AM)."""

    def __init__(self):
        super().__init__(
            name="unusual_login_time",
            description="Transaction during suspicious hours (2-4 AM local time)",
            max_risk_score=15.0
        )
        self.suspicious_hours = (2, 4)  # 2 AM to 4 AM

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if transaction occurred during suspicious hours."""
        if transaction.transaction_time is None:
            return self.get_result(False, 0, {"reason": "No transaction time available"})

        # Extract local hour from transaction_time
        local_hour = transaction.transaction_time.hour

        start_hour, end_hour = self.suspicious_hours

        if start_hour <= local_hour < end_hour:
            return self.get_result(
                True,
                15.0,
                {
                    "local_hour": local_hour,
                    "message": f"Transaction at {local_hour}:00 (suspicious hours)"
                }
            )

        return self.get_result(False, 0, {"local_hour": local_hour})
