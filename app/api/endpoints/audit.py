from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.audit_service import AuditService
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()


class AuditLogResponse(BaseModel):
    """Audit log response schema."""
    id: str
    transaction_id: str
    user_id: str
    event_type: str
    action: str
    fraud_score: str | None
    risk_level: str | None
    triggered_rules: list
    reason: str | None
    extra_metadata: dict
    performed_by: str | None
    ip_address: str | None
    audit_timestamp: datetime

    class Config:
        from_attributes = True


@router.get("/transaction/{transaction_id}", response_model=List[AuditLogResponse])
def get_transaction_audit_trail(
    transaction_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get complete audit trail for a transaction.

    Returns all audit log entries for the specified transaction,
    including the initial fraud check and any subsequent status changes.
    """
    service = AuditService(db)
    audit_logs = service.get_transaction_audit_trail(transaction_id)

    if not audit_logs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No audit logs found for transaction {transaction_id}"
        )

    return audit_logs


@router.get("/user/{user_id}", response_model=List[AuditLogResponse])
def get_user_audit_trail(
    user_id: str,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get audit trail for a specific user.

    Returns audit log entries for all transactions belonging to the user,
    ordered by most recent first.

    Parameters:
    - user_id: User identifier
    - limit: Maximum number of records to return (default: 100, max: 1000)
    """
    if limit > 1000:
        limit = 1000

    service = AuditService(db)
    audit_logs = service.get_user_audit_trail(user_id, limit=limit)

    return audit_logs
