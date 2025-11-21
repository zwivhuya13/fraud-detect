import uuid
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from app.models.transaction import Transaction, TransactionStatus, RiskLevel
from app.schemas.transaction import TransactionCreate, TransactionQuery
from app.services.fraud_detection import FraudDetectionEngine
from app.services.audit_service import AuditService


class TransactionService:
    """Service for managing transactions and fraud detection."""

    def __init__(self, db: Session):
        self.db = db
        self.fraud_engine = FraudDetectionEngine()
        self.audit_service = AuditService(db)

    def process_transaction(self, transaction_data: TransactionCreate, ip_address: Optional[str] = None) -> Transaction:
        """
        Process a new transaction through the fraud detection engine.

        Args:
            transaction_data: Transaction data from API request
            ip_address: Client IP address for audit logging

        Returns:
            Processed Transaction object with fraud analysis
        """
        # Create transaction object
        transaction = Transaction(
            id=str(uuid.uuid4()),
            **transaction_data.model_dump(),
            currency="ZAR",
        )

        # Build context for fraud detection
        context = self._build_fraud_context(transaction)

        # Evaluate transaction
        fraud_score, risk_level, triggered_rules, is_fraudulent = self.fraud_engine.evaluate_transaction(
            transaction, context
        )

        # Update transaction with results
        transaction.fraud_score = fraud_score
        transaction.risk_level = risk_level
        transaction.is_fraudulent = is_fraudulent
        transaction.status = self.fraud_engine.get_transaction_status(risk_level)
        transaction.triggered_rules = [rule.model_dump() for rule in triggered_rules]
        transaction.fraud_check_completed_at = datetime.utcnow()

        # Save to database
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)

        # Create audit log
        self.audit_service.log_fraud_check(
            transaction=transaction,
            triggered_rules=triggered_rules,
            ip_address=ip_address
        )

        return transaction

    def _build_fraud_context(self, transaction: Transaction) -> Dict[str, Any]:
        """
        Build context for fraud detection by gathering user history and statistics.

        Args:
            transaction: Transaction being evaluated

        Returns:
            Dictionary containing contextual information
        """
        context = {}

        # Get user's average transaction amount
        user_avg = self.db.query(func.avg(Transaction.amount)).filter(
            and_(
                Transaction.user_id == transaction.user_id,
                Transaction.status == TransactionStatus.APPROVED
            )
        ).scalar()
        context["user_average_transaction"] = float(user_avg) if user_avg else 0.0

        # Get recent failed transactions count (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_failed = self.db.query(func.count(Transaction.id)).filter(
            and_(
                Transaction.user_id == transaction.user_id,
                Transaction.status == TransactionStatus.BLOCKED,
                Transaction.created_at >= one_hour_ago
            )
        ).scalar()
        context["recent_failed_transactions"] = recent_failed or 0

        # Get recent transactions near threshold (last 24 hours)
        twenty_four_hours_ago = datetime.utcnow() - timedelta(hours=24)
        threshold = 999.99
        tolerance = threshold * 0.10
        near_threshold_count = self.db.query(func.count(Transaction.id)).filter(
            and_(
                Transaction.user_id == transaction.user_id,
                Transaction.amount >= (threshold - tolerance),
                Transaction.amount <= threshold,
                Transaction.created_at >= twenty_four_hours_ago
            )
        ).scalar()
        context["recent_near_threshold_count"] = near_threshold_count or 0

        return context

    def get_transaction(self, transaction_id: str) -> Optional[Transaction]:
        """Get a transaction by ID."""
        return self.db.query(Transaction).filter(Transaction.id == transaction_id).first()

    def query_transactions(self, query: TransactionQuery) -> List[Transaction]:
        """
        Query transactions with filters.

        Args:
            query: Query parameters

        Returns:
            List of transactions matching the criteria
        """
        filters = []

        if query.user_id:
            filters.append(Transaction.user_id == query.user_id)
        if query.status:
            filters.append(Transaction.status == query.status)
        if query.risk_level:
            filters.append(Transaction.risk_level == query.risk_level)
        if query.is_fraudulent is not None:
            filters.append(Transaction.is_fraudulent == query.is_fraudulent)
        if query.min_amount is not None:
            filters.append(Transaction.amount >= query.min_amount)
        if query.max_amount is not None:
            filters.append(Transaction.amount <= query.max_amount)
        if query.start_date:
            filters.append(Transaction.created_at >= query.start_date)
        if query.end_date:
            filters.append(Transaction.created_at <= query.end_date)

        db_query = self.db.query(Transaction)

        if filters:
            db_query = db_query.filter(and_(*filters))

        return db_query.order_by(Transaction.created_at.desc()).offset(query.offset).limit(query.limit).all()

    def get_fraud_statistics(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get fraud detection statistics.

        Args:
            user_id: Optional user ID to filter statistics

        Returns:
            Dictionary containing statistics
        """
        query = self.db.query(Transaction)

        if user_id:
            query = query.filter(Transaction.user_id == user_id)

        total = query.count()
        flagged = query.filter(Transaction.is_fraudulent == True).count()

        by_status = {
            status.value: query.filter(Transaction.status == status).count()
            for status in TransactionStatus
        }

        by_risk = {
            level.value: query.filter(Transaction.risk_level == level).count()
            for level in RiskLevel
        }

        avg_score = query.with_entities(func.avg(Transaction.fraud_score)).scalar() or 0.0

        return {
            "total_transactions": total,
            "fraudulent_transactions": flagged,
            "fraud_rate": (flagged / total * 100) if total > 0 else 0.0,
            "average_fraud_score": float(avg_score),
            "by_status": by_status,
            "by_risk_level": by_risk,
        }
