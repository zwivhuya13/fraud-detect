from typing import Dict, Any
from app.rules.base import FraudRule
from app.models.transaction import Transaction
from app.core.config import get_settings

settings = get_settings()


class HighRiskCountryRule(FraudRule):
    """Detects transactions from high-risk countries."""

    def __init__(self):
        super().__init__(
            name="high_risk_country",
            description="Transaction from high-risk country",
            max_risk_score=20.0
        )
        self.high_risk_countries = settings.HIGH_RISK_COUNTRIES

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if transaction originates from a high-risk country."""
        if not transaction.country_code:
            return self.get_result(False, 0, {"reason": "No country code available"})

        if transaction.country_code.upper() in self.high_risk_countries:
            return self.get_result(
                True,
                20.0,
                {
                    "country_code": transaction.country_code,
                    "message": f"Transaction from high-risk country: {transaction.country_code}"
                }
            )

        return self.get_result(False, 0, {"country_code": transaction.country_code})


class ProxyVPNTorRule(FraudRule):
    """Detects use of proxy, VPN, or TOR network."""

    def __init__(self):
        super().__init__(
            name="proxy_vpn_tor_usage",
            description="Use of proxy, VPN, or TOR detected",
            max_risk_score=25.0
        )

    def evaluate(self, transaction: Transaction, context: Dict[str, Any]) -> Dict[str, Any]:
        """Check if transaction uses proxy, VPN, or TOR."""
        detected = []
        risk_score = 0

        if transaction.uses_tor:
            detected.append("TOR")
            risk_score = 25.0  # TOR is highest risk
        elif transaction.uses_vpn:
            detected.append("VPN")
            risk_score = 15.0
        elif transaction.uses_proxy:
            detected.append("Proxy")
            risk_score = 10.0

        if detected:
            return self.get_result(
                True,
                risk_score,
                {
                    "detected_services": detected,
                    "ip_address": transaction.ip_address,
                    "message": f"Anonymization detected: {', '.join(detected)}"
                }
            )

        return self.get_result(False, 0, {})
