from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with validation."""

    # Application
    APP_NAME: str = "Fraud Detection System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: str

    # API
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["http://localhost:8000"]

    # Fraud Detection Thresholds
    HIGH_RISK_COUNTRIES: List[str] = ["NG", "GH", "KE"]
    HIGH_RISK_MCCS: List[str] = ["5967", "7995", "5122"]
    SUSPICIOUS_HOURS_START: int = 2
    SUSPICIOUS_HOURS_END: int = 4
    VELOCITY_TIME_WINDOW_MINUTES: int = 60
    MAX_FAILED_TRANSACTIONS: int = 3
    THRESHOLD_EVASION_AMOUNT: float = 999.99
    NEW_ACCOUNT_DAYS: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
