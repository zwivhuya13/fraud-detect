from typing import List, Dict, Any, Tuple
from app.models.transaction import Transaction, RiskLevel, TransactionStatus
from app.rules.base import FraudRule
from app.rules.behavioral_rules import HighTransactionAmountRule, UnusualLoginTimeRule
from app.rules.geographic_rules import HighRiskCountryRule, ProxyVPNTorRule
from app.rules.payment_rules import VirtualCardHighValueRule, HighRiskMerchantRule
from app.rules.user_profile_rules import NewAccountHighValueRule, FrequentPasswordResetRule
from app.rules.velocity_rules import MultipleFailedTransactionsRule, ThresholdEvasionRule
from app.schemas.transaction import FraudCheckResult


class FraudDetectionEngine:
    """
    Core fraud detection engine that evaluates transactions against multiple rules.

    The engine uses a weighted scoring system where each rule contributes a score
    based on risk level. Final scores are normalized to 0-100 scale.
    """

    def __init__(self):
        """Initialize the fraud detection engine with all rules."""
        self.rules: List[FraudRule] = [
            # Behavioral anomalies
            HighTransactionAmountRule(),
            UnusualLoginTimeRule(),

            # Geographic & IP risk
            HighRiskCountryRule(),
            ProxyVPNTorRule(),

            # Payment method red flags
            VirtualCardHighValueRule(),
            HighRiskMerchantRule(),

            # User profile risk
            NewAccountHighValueRule(),
            FrequentPasswordResetRule(),

            # Velocity and pattern rules
            MultipleFailedTransactionsRule(),
            ThresholdEvasionRule(),
        ]

        # Risk level thresholds
        self.risk_thresholds = {
            RiskLevel.LOW: (0, 25),
            RiskLevel.MEDIUM: (25, 50),
            RiskLevel.HIGH: (50, 75),
            RiskLevel.CRITICAL: (75, 100),
        }

    def evaluate_transaction(
        self, transaction: Transaction, context: Dict[str, Any]
    ) -> Tuple[float, RiskLevel, List[FraudCheckResult], bool]:
        """
        Evaluate a transaction against all fraud detection rules.

        Args:
            transaction: Transaction to evaluate
            context: Additional context (user history, statistics, etc.)

        Returns:
            Tuple containing:
            - fraud_score: Overall fraud score (0-100)
            - risk_level: Risk level classification
            - triggered_rules: List of triggered rules with details
            - is_fraudulent: Boolean flag for high-risk transactions
        """
        triggered_rules = []
        total_score = 0.0

        # Evaluate all rules
        for rule in self.rules:
            result = rule.evaluate(transaction, context)

            if result["triggered"]:
                # Convert to FraudCheckResult schema
                fraud_check_result = FraudCheckResult(
                    rule_name=result["rule_name"],
                    description=result["description"],
                    risk_contribution=result["risk_score"],
                    details=result["details"]
                )
                triggered_rules.append(fraud_check_result)
                total_score += result["risk_score"]

        # Normalize score to 0-100 range
        # Cap at 100 even if multiple rules trigger
        fraud_score = min(total_score, 100.0)

        # Determine risk level
        risk_level = self._calculate_risk_level(fraud_score)

        # Flag as fraudulent if critical or high risk
        is_fraudulent = risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]

        return fraud_score, risk_level, triggered_rules, is_fraudulent

    def _calculate_risk_level(self, score: float) -> RiskLevel:
        """
        Calculate risk level based on fraud score.

        Args:
            score: Fraud score (0-100)

        Returns:
            RiskLevel enum value
        """
        for level, (min_score, max_score) in self.risk_thresholds.items():
            if min_score <= score < max_score:
                return level

        # If score is exactly 100 or above
        return RiskLevel.CRITICAL

    def get_transaction_status(self, risk_level: RiskLevel) -> TransactionStatus:
        """
        Determine transaction status based on risk level.

        Args:
            risk_level: Calculated risk level

        Returns:
            TransactionStatus enum value
        """
        status_mapping = {
            RiskLevel.LOW: TransactionStatus.APPROVED,
            RiskLevel.MEDIUM: TransactionStatus.FLAGGED,
            RiskLevel.HIGH: TransactionStatus.FLAGGED,
            RiskLevel.CRITICAL: TransactionStatus.BLOCKED,
        }
        return status_mapping.get(risk_level, TransactionStatus.FLAGGED)

    def add_rule(self, rule: FraudRule) -> None:
        """
        Add a new fraud detection rule to the engine.

        Args:
            rule: FraudRule instance to add
        """
        self.rules.append(rule)

    def remove_rule(self, rule_name: str) -> bool:
        """
        Remove a fraud detection rule by name.

        Args:
            rule_name: Name of the rule to remove

        Returns:
            True if rule was found and removed, False otherwise
        """
        for i, rule in enumerate(self.rules):
            if rule.name == rule_name:
                self.rules.pop(i)
                return True
        return False

    def get_rules_summary(self) -> List[Dict[str, Any]]:
        """
        Get a summary of all active rules.

        Returns:
            List of dictionaries containing rule information
        """
        return [
            {
                "name": rule.name,
                "description": rule.description,
                "max_risk_score": rule.max_risk_score,
            }
            for rule in self.rules
        ]
