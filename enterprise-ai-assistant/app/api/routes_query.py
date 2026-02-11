"""Query endpoint — RAG-powered question answering."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import verify_api_key
from app.models.database import get_db
from app.models.schemas import QueryRequest, QueryResponse
from app.services.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/api/v1", tags=["Query"])


@router.post("/query", response_model=QueryResponse)
async def ask_question(
    body: QueryRequest,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """Ask a question and receive an AI-generated answer based on indexed documents.

    The RAG pipeline retrieves the most relevant document chunks, then
    sends them as context to the LLM to produce a grounded answer.
    """
    pipeline = RAGPipeline(db)
    result = pipeline.answer_question(
        question=body.question,
        top_k=body.top_k,
        api_key_prefix=api_key[:8] + "...",
    )
    return QueryResponse(**result)
