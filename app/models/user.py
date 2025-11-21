from sqlalchemy import Column, String, DateTime, Float, Integer
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    """User model for storing user profiles and statistics."""

    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)

    # User statistics for fraud detection
    average_transaction_amount = Column(Float, default=0.0, nullable=False)
    total_transactions = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"
