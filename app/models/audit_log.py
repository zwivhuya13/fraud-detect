from sqlalchemy import Column, String, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.core.database import Base


class AuditLog(Base):
    """Audit log model for tracking all fraud detection decisions and events."""

    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, index=True)
    transaction_id = Column(String, nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)

    # Event details
    event_type = Column(String, nullable=False, index=True)  # e.g., "fraud_check", "status_change"
    action = Column(String, nullable=False)  # e.g., "flagged", "approved", "blocked"

    # Decision details
    fraud_score = Column(String, nullable=True)
    risk_level = Column(String, nullable=True)
    triggered_rules = Column(JSON, default=list, nullable=False)

    # Context
    reason = Column(Text, nullable=True)
    extra_metadata = Column(JSON, default=dict, nullable=False)

    # Audit trail
    performed_by = Column(String, nullable=True)  # system or user
    ip_address = Column(String, nullable=True)
    audit_timestamp = Column(DateTime, server_default=func.now(), nullable=False, index=True)

    def __repr__(self):
        return f"<AuditLog(id={self.id}, transaction_id={self.transaction_id}, action={self.action})>"
