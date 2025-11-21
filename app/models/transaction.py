from sqlalchemy import Column, String, Float, DateTime, Boolean, Integer, JSON, Enum as SQLEnum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class TransactionStatus(str, enum.Enum):
    """Transaction status enumeration."""
    PENDING = "pending"
    APPROVED = "approved"
    FLAGGED = "flagged"
    BLOCKED = "blocked"


class RiskLevel(str, enum.Enum):
    """Risk level enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Transaction(Base):
    """Transaction model for storing transaction data and fraud analysis results."""

    __tablename__ = "transactions"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="ZAR", nullable=False)

    # Transaction metadata
    merchant_name = Column(String, nullable=True)
    merchant_category_code = Column(String, nullable=True, index=True)
    payment_method = Column(String, nullable=False)
    is_virtual_card = Column(Boolean, default=False)

    # Geographic and network data
    country_code = Column(String, nullable=True, index=True)
    ip_address = Column(String, nullable=True)
    uses_proxy = Column(Boolean, default=False)
    uses_vpn = Column(Boolean, default=False)
    uses_tor = Column(Boolean, default=False)

    # User context
    account_age_days = Column(Integer, nullable=True)
    recent_failed_logins = Column(Integer, default=0)
    recent_password_resets = Column(Integer, default=0)

    # Transaction timing
    transaction_time = Column(DateTime, nullable=False)

    # Fraud detection results
    fraud_score = Column(Float, default=0.0, nullable=False)
    risk_level = Column(SQLEnum(RiskLevel), default=RiskLevel.LOW, nullable=False)
    status = Column(SQLEnum(TransactionStatus), default=TransactionStatus.PENDING, nullable=False)
    is_fraudulent = Column(Boolean, default=False, nullable=False)
    triggered_rules = Column(JSON, default=list, nullable=False)

    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    fraud_check_completed_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Transaction(id={self.id}, user_id={self.user_id}, amount={self.amount}, status={self.status})>"
