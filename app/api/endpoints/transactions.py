from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.transaction import TransactionStatus, RiskLevel
from app.schemas.transaction import TransactionCreate, TransactionResponse, TransactionDetailResponse, TransactionQuery
from app.services.transaction_service import TransactionService

router = APIRouter()


@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def process_transaction(
    transaction: TransactionCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Process a new transaction through the fraud detection system.

    This endpoint:
    1. Receives transaction data
    2. Runs it through all fraud detection rules
    3. Calculates a fraud score and risk level
    4. Determines if the transaction should be approved, flagged, or blocked
    5. Stores the result in the database
    6. Creates an audit log entry

    Returns the processed transaction with fraud analysis results.
    """
    service = TransactionService(db)
    client_ip = request.client.host if request.client else None

    try:
        result = service.process_transaction(transaction, ip_address=client_ip)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing transaction: {str(e)}"
        )


@router.get("/{transaction_id}", response_model=TransactionDetailResponse)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Retrieve a specific transaction by ID.

    Returns the complete transaction record including all details and fraud analysis results.
    """
    service = TransactionService(db)
    transaction = service.get_transaction(transaction_id)

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction {transaction_id} not found"
        )

    return transaction


@router.get("/", response_model=List[TransactionDetailResponse])
def query_transactions(
    user_id: Optional[str] = None,
    status: Optional[str] = None,
    risk_level: Optional[str] = None,
    is_fraudulent: Optional[bool] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Query transactions with filters using query parameters.

    Parameters:
    - user_id: Filter by specific user
    - status: Filter by transaction status (pending, approved, flagged, blocked)
    - risk_level: Filter by risk level (low, medium, high, critical)
    - is_fraudulent: Filter flagged transactions (true/false)
    - min_amount: Minimum transaction amount
    - max_amount: Maximum transaction amount
    - start_date: Filter transactions after this date (ISO format)
    - end_date: Filter transactions before this date (ISO format)
    - limit: Maximum number of results (default: 100, max: 1000)
    - offset: Number of results to skip (default: 0)

    Returns a list of transactions matching the criteria.
    """
    # Convert status and risk_level strings to enums if provided
    status_enum = TransactionStatus(status) if status else None
    risk_level_enum = RiskLevel(risk_level) if risk_level else None

    # Create query object from parameters
    query = TransactionQuery(
        user_id=user_id,
        status=status_enum,
        risk_level=risk_level_enum,
        is_fraudulent=is_fraudulent,
        min_amount=min_amount,
        max_amount=max_amount,
        start_date=start_date,
        end_date=end_date,
        limit=min(limit, 1000),
        offset=offset
    )

    service = TransactionService(db)
    return service.query_transactions(query)


@router.get("/statistics/fraud", response_model=Dict[str, Any])
def get_fraud_statistics(
    user_id: str = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get fraud detection statistics.

    Provides:
    - Total transaction count
    - Number of fraudulent transactions
    - Fraud rate percentage
    - Average fraud score
    - Breakdown by status
    - Breakdown by risk level

    Optional: Filter by user_id to get user-specific statistics.
    """
    service = TransactionService(db)
    return service.get_fraud_statistics(user_id=user_id)
