from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.transaction import TransactionStatus, RiskLevel


class TransactionBase(BaseModel):
    """Base transaction schema."""
    user_id: str = Field(..., description="Unique user identifier")
    amount: float = Field(..., gt=0, description="Transaction amount in ZAR")
    merchant_name: Optional[str] = Field(None, description="Merchant name")
    merchant_category_code: Optional[str] = Field(None, description="MCC code")
    payment_method: str = Field(..., description="Payment method (e.g., card, bank_transfer)")
    is_virtual_card: bool = Field(False, description="Whether a virtual card was used")

    # Geographic and network
    country_code: Optional[str] = Field(None, max_length=2, description="ISO country code")
    ip_address: Optional[str] = Field(None, description="Transaction IP address")
    uses_proxy: bool = Field(False, description="Whether proxy was detected")
    uses_vpn: bool = Field(False, description="Whether VPN was detected")
    uses_tor: bool = Field(False, description="Whether TOR was detected")

    # User context
    account_age_days: Optional[int] = Field(None, ge=0, description="Age of account in days")
    recent_failed_logins: int = Field(0, ge=0, description="Failed login attempts")
    recent_password_resets: int = Field(0, ge=0, description="Recent password reset count")

    # Timing
    transaction_time: datetime = Field(..., description="Transaction timestamp")

    @validator('country_code')
    def validate_country_code(cls, v):
        if v and len(v) != 2:
            raise ValueError('Country code must be 2 characters')
        return v.upper() if v else v


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""
    pass


class FraudCheckResult(BaseModel):
    """Fraud check result schema."""
    rule_name: str = Field(..., description="Name of the triggered rule")
    description: str = Field(..., description="Rule description")
    risk_contribution: float = Field(..., ge=0, le=100, description="Risk score contribution")
    details: dict = Field(default_factory=dict, description="Additional details")


class TransactionResponse(BaseModel):
    """Schema for transaction response - returns only fraud analysis results."""
    id: str
    fraud_score: float = Field(..., ge=0, le=100, description="Overall fraud score (0-100)")
    risk_level: RiskLevel
    status: TransactionStatus
    is_fraudulent: bool
    triggered_rules: List[FraudCheckResult]
    created_at: datetime
    fraud_check_completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class TransactionDetailResponse(TransactionBase):
    """Schema for detailed transaction response - includes all fields."""
    id: str
    currency: str = "ZAR"
    fraud_score: float = Field(..., ge=0, le=100, description="Overall fraud score (0-100)")
    risk_level: RiskLevel
    status: TransactionStatus
    is_fraudulent: bool
    triggered_rules: List[FraudCheckResult]
    created_at: datetime
    fraud_check_completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class TransactionQuery(BaseModel):
    """Schema for querying transactions."""
    user_id: Optional[str] = None
    status: Optional[TransactionStatus] = None
    risk_level: Optional[RiskLevel] = None
    is_fraudulent: Optional[bool] = None
    min_amount: Optional[float] = Field(None, ge=0)
    max_amount: Optional[float] = Field(None, ge=0)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = Field(100, ge=1, le=1000)
    offset: int = Field(0, ge=0)
