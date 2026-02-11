"""Workflow automation endpoints — tickets and report summaries."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.security import verify_api_key
from app.models.database import get_db
from app.models.schemas import (
    ReportRequest,
    ReportResponse,
    TicketCreate,
    TicketOut,
)
from app.services.workflow import WorkflowService

router = APIRouter(prefix="/api/v1/workflows", tags=["Workflows"])


# ── Tickets ───────────────────────────────────────────────
@router.post("/ticket", response_model=TicketOut, status_code=201)
async def create_ticket(
    body: TicketCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """Create a new support ticket via workflow automation."""
    svc = WorkflowService(db)
    ticket = svc.create_ticket(
        title=body.title,
        description=body.description,
        priority=body.priority,
        created_by=api_key[:8] + "...",
    )
    return ticket


@router.get("/tickets", response_model=list[TicketOut])
async def list_tickets(
    status: str | None = Query(default=None, pattern="^(open|in_progress|closed)$"),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """List support tickets, optionally filtered by status."""
    svc = WorkflowService(db)
    tickets = svc.list_tickets(limit=limit, status=status)
    return tickets


# ── Reports ───────────────────────────────────────────────
@router.post("/report", response_model=ReportResponse)
async def generate_report(
    body: ReportRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """Generate a report summary on a given topic using indexed documents."""
    svc = WorkflowService(db)
    result = svc.generate_report(topic=body.topic, max_length=body.max_length)
    return ReportResponse(**result)
