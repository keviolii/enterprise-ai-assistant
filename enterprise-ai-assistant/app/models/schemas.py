"""Pydantic schemas for API request and response models."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# ══════════════════════════════════════════════════════════
# Query (RAG Pipeline)
# ══════════════════════════════════════════════════════════
class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000, description="The question to ask.")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of context chunks to retrieve.")

    model_config = {"json_schema_extra": {"examples": [{"question": "What is the PTO policy?", "top_k": 5}]}}


class SourceChunk(BaseModel):
    document_title: str
    chunk_index: int
    content_preview: str
    relevance_score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    query: str
    latency_ms: float


# ══════════════════════════════════════════════════════════
# Documents
# ══════════════════════════════════════════════════════════
class DocumentUpload(BaseModel):
    title: str = Field(..., min_length=1, max_length=512)
    content: str = Field(..., min_length=10, description="Raw text content to index.")
    source: str = Field(default="upload", max_length=1024)


class DocumentOut(BaseModel):
    id: UUID
    title: str
    source: str
    chunk_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentOut]
    total: int


# ══════════════════════════════════════════════════════════
# Workflows — Tickets
# ══════════════════════════════════════════════════════════
class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=512)
    description: str = Field(..., min_length=10, max_length=5000)
    priority: str = Field(default="medium", pattern="^(low|medium|high|critical)$")


class TicketOut(BaseModel):
    id: UUID
    title: str
    description: str
    priority: str
    status: str
    created_by: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════
# Workflows — Reports
# ══════════════════════════════════════════════════════════
class ReportRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=500, description="Topic to summarize.")
    max_length: int = Field(default=500, ge=50, le=2000, description="Target summary word count.")


class ReportResponse(BaseModel):
    topic: str
    summary: str
    sources_referenced: int
    generated_at: datetime


# ══════════════════════════════════════════════════════════
# Health
# ══════════════════════════════════════════════════════════
class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str


class ReadinessResponse(BaseModel):
    status: str
    database: str
    llm: str
