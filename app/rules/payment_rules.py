from typing import Dict, Any
from app.rules.base import FraudRule
from app.models.transaction import Transaction


class VirtualCardHighValueRule(FraudRule):
    """Detects high-value purchases with virtual cards."""

    def __init__(self):
        super().__init__(
            name="virtual_card_high_value",
            description="Virtual card used for high-value purchase",
            max_risk_score=20.0
        )
        self.high_value_threshold = 5000.0  # ZAR

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if virtual card is used for high-value transaction."""
        if not transaction.is_virtual_card:
            return self.get_result(False, 0, {})

        if transaction.amount >= self.high_value_threshold:
            return self.get_result(
                True,
                20.0,
                {
                    "amount": transaction.amount,
                    "threshold": self.high_value_threshold,
                    "message": f"Virtual card used for R{transaction.amount:.2f} (threshold: R{self.high_value_threshold:.2f})"
                }
            )

        # Medium risk for virtual cards with moderate amounts
        if transaction.amount >= self.high_value_threshold / 2:
            return self.get_result(
                True,
                10.0,
                {
                    "amount": transaction.amount,
                    "message": f"Virtual card used for moderate amount: R{transaction.amount:.2f}"
                }
            )

        return self.get_result(False, 0, {"amount": transaction.amount})


class HighRiskMerchantRule(FraudRule):
    """Detects transactions with high-risk merchant category codes."""

    def __init__(self):
        super().__init__(
            name="high_risk_merchant",
            description="Transaction with high-risk merchant category",
            max_risk_score=15.0
        )
        # High-risk MCCs: Gambling, Wire Transfers, Cryptocurrency
        self.high_risk_mccs = {
            "5967": "Direct Marketing - Inbound Telemarketing",
            "7995": "Gambling",
            "5122": "Drugs and Pharmaceuticals",
            "6051": "Cryptocurrency",
            "4829": "Wire Transfer Money Orders"
        }

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if merchant category is high-risk."""
        if not transaction.merchant_category_code:
            return self.get_result(False, 0, {"reason": "No MCC available"})

        mcc = transaction.merchant_category_code
        if mcc in self.high_risk_mccs:
            return self.get_result(
                True,
                15.0,
                {
                    "mcc": mcc,
                    "category": self.high_risk_mccs[mcc],
                    "message": f"High-risk merchant category: {self.high_risk_mccs[mcc]}"
                }
            )

        return self.get_result(False, 0, {"mcc": mcc})
