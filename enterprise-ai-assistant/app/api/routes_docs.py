"""Document management endpoints — upload, list, delete."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import verify_api_key
from app.models.database import Document, get_db
from app.models.schemas import DocumentListResponse, DocumentOut, DocumentUpload
from app.services.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/api/v1/documents", tags=["Documents"])


@router.post("", response_model=DocumentOut, status_code=201)
async def upload_document(
    body: DocumentUpload,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """Upload and index a new document into the vector store.

    The document will be chunked, embedded, and stored for future retrieval.
    """
    pipeline = RAGPipeline(db)
    doc = pipeline.index_document(title=body.title, content=body.content, source=body.source)
    return doc


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """List all indexed documents with pagination."""
    total = db.query(Document).count()
    docs = (
        db.query(Document)
        .order_by(Document.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return DocumentListResponse(documents=[DocumentOut.model_validate(d) for d in docs], total=total)


@router.delete("/{doc_id}", status_code=204)
async def delete_document(
    doc_id: UUID,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key),
):
    """Remove a document and all its chunks from the vector store."""
    pipeline = RAGPipeline(db)
    deleted = pipeline.delete_document(doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found.")
