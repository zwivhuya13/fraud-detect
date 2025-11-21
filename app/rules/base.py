from abc import ABC, abstractmethod
from typing import Dict, Any
from app.models.transaction import Transaction


class FraudRule(ABC):
    """Abstract base class for fraud detection rules."""

    def __init__(self, name: str, description: str, max_risk_score: float = 20.0):
        """
        Initialize a fraud rule.

        Args:
            name: Rule identifier
            description: Human-readable description
            max_risk_score: Maximum risk score this rule can contribute (0-100)
        """
        self.name = name
        self.description = description
        self.max_risk_score = max_risk_score

    @abstractmethod
    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the rule against a transaction.

        Args:
            transaction: Transaction to evaluate
            context: Additional context (user history, statistics, etc.)

        Returns:
            Dictionary containing:
                - triggered: bool
                - risk_score: float (0 to max_risk_score)
                - details: dict with additional information
        """
        pass

    def get_result(self, triggered: bool, risk_score: float, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create a standardized result dictionary.

        Args:
            triggered: Whether the rule was triggered
            risk_score: Risk score (will be capped at max_risk_score)
            details: Additional details about the evaluation

        Returns:
            Standardized result dictionary
        """
        return {
            "rule_name": self.name,
            "description": self.description,
            "triggered": triggered,
            "risk_score": min(risk_score, self.max_risk_score),
            "details": details or {}
        }
