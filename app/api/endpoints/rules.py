from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from app.core.security import get_current_user
from app.services.fraud_detection import FraudDetectionEngine
from pydantic import BaseModel

router = APIRouter()


class RuleSummary(BaseModel):
    """Rule summary schema."""
    name: str
    description: str
    max_risk_score: float


@router.get("/", response_model=Dict[str, Any])
def get_fraud_detection_rules(current_user: dict = Depends(get_current_user)):
    """
    Get comprehensive information about the fraud detection system and all active rules.

    Returns:
    - Total number of active rules
    - Detailed information about each rule (name, description, max risk score)
    - Risk level thresholds (low, medium, high, critical)
    - Status determination mapping (how risk levels map to transaction statuses)
    - System description

    This endpoint provides all information needed to understand how the fraud detection engine works.
    """
    engine = FraudDetectionEngine()

    return {
        "total_rules": len(engine.rules),
        "rules": engine.get_rules_summary(),
        "risk_thresholds": {
            level.value: {"min": min_score, "max": max_score}
            for level, (min_score, max_score) in engine.risk_thresholds.items()
        },
        "status_mapping": {
            "low": "approved",
            "medium": "flagged",
            "high": "flagged",
            "critical": "blocked"
        },
        "description": "Rules-based fraud detection engine that evaluates transactions against multiple criteria"
    }
