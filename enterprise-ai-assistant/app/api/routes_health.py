"""Health and readiness check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.database import get_db
from app.models.schemas import HealthResponse, ReadinessResponse

router = APIRouter(prefix="/api/v1/health", tags=["Health"])


@router.get("", response_model=HealthResponse)
async def health_check():
    """Basic liveness check."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        environment=settings.app_env,
    )


@router.get("/ready", response_model=ReadinessResponse)
async def readiness_check(db: Session = Depends(get_db)):
    """Deep readiness check — verifies database and LLM connectivity."""
    # Database check
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unavailable"

    # LLM check
    llm_status = "ok"
    try:
        from app.services.llm import get_llm_service
        if not get_llm_service().health_check():
            llm_status = "unavailable"
    except Exception:
        llm_status = "unavailable"

    overall = "ready" if db_status == "ok" and llm_status == "ok" else "degraded"
    return ReadinessResponse(status=overall, database=db_status, llm=llm_status)
