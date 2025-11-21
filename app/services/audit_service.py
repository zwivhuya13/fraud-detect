import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from app.models.transaction import Transaction
from app.schemas.transaction import FraudCheckResult


class AuditService:
    """Service for audit logging and compliance tracking."""

    def __init__(self, db: Session):
        self.db = db

    def log_fraud_check(
        self,
        transaction: Transaction,
        triggered_rules: List[FraudCheckResult],
        ip_address: Optional[str] = None,
        performed_by: str = "system"
    ) -> AuditLog:
        """
        Log a fraud detection check.

        Args:
            transaction: Transaction that was checked
            triggered_rules: List of rules that were triggered
            ip_address: IP address of the request
            performed_by: Who performed the check (system or username)

        Returns:
            Created AuditLog object
        """
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            transaction_id=transaction.id,
            user_id=transaction.user_id,
            event_type="fraud_check",
            action=transaction.status.value,
            fraud_score=str(transaction.fraud_score),
            risk_level=transaction.risk_level.value,
            triggered_rules=[rule.model_dump() for rule in triggered_rules],
            reason=self._build_reason_summary(transaction, triggered_rules),
            extra_metadata={
                "amount": transaction.amount,
                "currency": transaction.currency,
                "merchant": transaction.merchant_name,
                "payment_method": transaction.payment_method,
                "country_code": transaction.country_code,
            },
            performed_by=performed_by,
            ip_address=ip_address,
        )

        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)

        return audit_log

    def log_status_change(
        self,
        transaction: Transaction,
        old_status: str,
        new_status: str,
        reason: str,
        performed_by: str,
        ip_address: Optional[str] = None
    ) -> AuditLog:
        """
        Log a manual status change.

        Args:
            transaction: Transaction that was updated
            old_status: Previous status
            new_status: New status
            reason: Reason for the change
            performed_by: Username of who made the change
            ip_address: IP address of the request

        Returns:
            Created AuditLog object
        """
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            transaction_id=transaction.id,
            user_id=transaction.user_id,
            event_type="status_change",
            action=f"{old_status} -> {new_status}",
            fraud_score=str(transaction.fraud_score),
            risk_level=transaction.risk_level.value,
            triggered_rules=transaction.triggered_rules,
            reason=reason,
            extra_metadata={
                "old_status": old_status,
                "new_status": new_status,
            },
            performed_by=performed_by,
            ip_address=ip_address,
        )

        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)

        return audit_log

    def get_transaction_audit_trail(self, transaction_id: str) -> List[AuditLog]:
        """
        Get complete audit trail for a transaction.

        Args:
            transaction_id: Transaction ID

        Returns:
            List of audit logs ordered by audit timestamp
        """
        return (
            self.db.query(AuditLog)
            .filter(AuditLog.transaction_id == transaction_id)
            .order_by(AuditLog.audit_timestamp.desc())
            .all()
        )

    def get_user_audit_trail(self, user_id: str, limit: int = 100) -> List[AuditLog]:
        """
        Get audit trail for a user.

        Args:
            user_id: User ID
            limit: Maximum number of records to return

        Returns:
            List of audit logs ordered by audit timestamp
        """
        return (
            self.db.query(AuditLog)
            .filter(AuditLog.user_id == user_id)
            .order_by(AuditLog.audit_timestamp.desc())
            .limit(limit)
            .all()
        )

    def _build_reason_summary(self, transaction: Transaction, triggered_rules: List[FraudCheckResult]) -> str:
        """
        Build a human-readable summary of why a transaction was flagged.

        Args:
            transaction: Transaction that was checked
            triggered_rules: List of triggered rules

        Returns:
            Summary string
        """
        if not triggered_rules:
            return "No fraud indicators detected - transaction approved"

        if len(triggered_rules) == 1:
            return f"Flagged: {triggered_rules[0].description}"

        rule_names = [rule.rule_name for rule in triggered_rules]
        return f"Flagged by {len(triggered_rules)} rules: {', '.join(rule_names)}"
