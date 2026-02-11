"""Workflow automation: ticket creation and report generation."""

import uuid
from datetime import datetime, timezone

import structlog
from sqlalchemy.orm import Session

from app.models.database import Ticket
from app.services.llm import get_llm_service
from app.services.rag_pipeline import RAGPipeline

logger = structlog.get_logger()


class WorkflowService:
    """Handles automated workflows — ticket creation and report summaries."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.llm = get_llm_service()

    # ── Ticket Creation ───────────────────────────────────
    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str = "medium",
        created_by: str | None = None,
    ) -> Ticket:
        """Create a new support ticket."""
        ticket = Ticket(
            id=uuid.uuid4(),
            title=title,
            description=description,
            priority=priority,
            status="open",
            created_by=created_by,
        )
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)

        logger.info("ticket_created", ticket_id=str(ticket.id), priority=priority)
        return ticket

    def list_tickets(self, limit: int = 50, status: str | None = None) -> list[Ticket]:
        """List tickets, optionally filtered by status."""
        query = self.db.query(Ticket)
        if status:
            query = query.filter(Ticket.status == status)
        return query.order_by(Ticket.created_at.desc()).limit(limit).all()

    # ── Report Summary Generation ─────────────────────────
    def generate_report(self, topic: str, max_length: int = 500) -> dict:
        """Retrieve relevant context and generate a report summary."""
        rag = RAGPipeline(self.db)
        chunks = rag.retrieve(topic, top_k=8)

        summary = self.llm.generate_report_summary(topic, chunks, max_length)

        logger.info("report_generated", topic=topic, sources=len(chunks))

        return {
            "topic": topic,
            "summary": summary,
            "sources_referenced": len(chunks),
            "generated_at": datetime.now(timezone.utc),
        }
