from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import get_settings
from app.core.database import Base, engine
from app.api.endpoints import auth, transactions, audit, rules
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    # Fraud Detection System API

    A production-grade fraud detection system that processes categorized transaction events
    and flags potential fraud using a rules-based engine.

    ## Features

    - **Real-time Fraud Detection**: Evaluate transactions against multiple fraud rules
    - **Risk Scoring**: Calculate fraud scores (0-100) based on various criteria
    - **Automatic Classification**: Assign risk levels (low, medium, high, critical)
    - **Transaction Management**: Approve, flag, or block transactions automatically
    - **Comprehensive Audit Logging**: Track all decisions with full audit trail
    - **Flexible Rule Engine**: Easily extensible rule-based system
    - **Secure API**: JWT-based authentication for all endpoints

    ## Fraud Detection Rules

    The system implements the following categories of fraud detection:

    1. **Behavioral Anomalies**
       - Sudden changes in transaction size
       - Unusual login/transaction times

    2. **Geographic & IP Risk**
       - High-risk countries
       - Proxy/VPN/TOR usage

    3. **Payment Method Red Flags**
       - Virtual cards for high-value purchases
       - High-risk merchant categories

    4. **User Profile Risk**
       - New accounts with high-value transactions
       - Frequent password resets/failed logins

    5. **Velocity & Pattern Rules**
       - Multiple failed transactions
       - Threshold evasion (structuring)

    ## Getting Started

    1. Register a user account: `POST /api/v1/auth/register`
    2. Login to get access token: `POST /api/v1/auth/login`
    3. Use the token in Authorization header: `Bearer <token>`
    4. Process transactions: `POST /api/v1/transactions`

    ## Currency

    All amounts are in South African Rand (ZAR).
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed messages."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body,
            "message": "Request validation failed"
        },
    )


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    """Handle database errors."""
    logger.error(f"Database error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database error occurred", "message": "Please try again later"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors."""
    logger.error(f"Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred", "message": str(exc)},
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """Check if the API is running."""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


# Include routers
app.include_router(auth.router, prefix=f"{settings.API_PREFIX}/auth", tags=["Authentication"])
app.include_router(transactions.router, prefix=f"{settings.API_PREFIX}/transactions", tags=["Transactions"])
app.include_router(audit.router, prefix=f"{settings.API_PREFIX}/audit", tags=["Audit Logs"])
app.include_router(rules.router, prefix=f"{settings.API_PREFIX}/rules", tags=["Fraud Rules"])


@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} is starting...")
    logger.info(f"API documentation available at: /docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown information."""
    logger.info(f"{settings.APP_NAME} is shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
