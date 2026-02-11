"""RAG Pipeline: document indexing, vector retrieval, and answer generation."""

import json
import time
import uuid

import structlog
from sqlalchemy import text as sa_text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.database import Document, DocumentChunk, InteractionLog
from app.services.embedding import get_embedding_service
from app.services.llm import get_llm_service
from app.utils.text_processing import chunk_text, sanitize_input

logger = structlog.get_logger()


class RAGPipeline:
    """Orchestrates the full Retrieval-Augmented Generation flow."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.embedder = get_embedding_service()
        self.llm = get_llm_service()

    # ── Index a document ──────────────────────────────────
    def index_document(self, title: str, content: str, source: str = "upload") -> Document:
        """Chunk, embed, and store a document in the vector store."""
        sanitized = sanitize_input(content)
        chunks = chunk_text(sanitized, self.settings.chunk_size, self.settings.chunk_overlap)

        doc_id = uuid.uuid4()
        doc = Document(id=doc_id, title=title, source=source, chunk_count=len(chunks))
        self.db.add(doc)

        logger.info("indexing_document", title=title, chunks=len(chunks))

        # Embed all chunks in one batch call
        embeddings = self.embedder.embed_batch(chunks)

        for i, (chunk_text_content, embedding) in enumerate(zip(chunks, embeddings)):
            chunk = DocumentChunk(
                document_id=doc_id,
                document_title=title,
                chunk_index=i,
                content=chunk_text_content,
                embedding=embedding,
                token_count=len(chunk_text_content.split()),
            )
            self.db.add(chunk)

        self.db.commit()
        self.db.refresh(doc)
        logger.info("document_indexed", doc_id=str(doc_id), chunks_stored=len(chunks))
        return doc

    # ── Retrieve relevant chunks ──────────────────────────
    def retrieve(self, query: str, top_k: int | None = None) -> list[dict]:
        """Embed the query and find the most similar document chunks."""
        k = top_k or self.settings.top_k_results
        query_embedding = self.embedder.embed_text(sanitize_input(query))

        # pgvector cosine distance operator: <=>
        results = self.db.execute(
            sa_text("""
                SELECT id, document_title, chunk_index, content,
                       1 - (embedding <=> :embedding) AS similarity
                FROM document_chunks
                ORDER BY embedding <=> :embedding
                LIMIT :k
            """),
            {"embedding": str(query_embedding), "k": k},
        ).fetchall()

        return [
            {
                "id": str(row.id),
                "document_title": row.document_title,
                "chunk_index": row.chunk_index,
                "content": row.content,
                "similarity": round(float(row.similarity), 4),
            }
            for row in results
        ]

    # ── Full Q&A flow ─────────────────────────────────────
    def answer_question(self, question: str, top_k: int = 5, api_key_prefix: str = "") -> dict:
        """End-to-end: retrieve context → generate answer → log interaction."""
        start = time.perf_counter()

        chunks = self.retrieve(question, top_k)
        answer = self.llm.generate_answer(question, chunks)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        # Build response
        sources = [
            {
                "document_title": c["document_title"],
                "chunk_index": c["chunk_index"],
                "content_preview": c["content"][:200] + "..." if len(c["content"]) > 200 else c["content"],
                "relevance_score": c["similarity"],
            }
            for c in chunks
        ]

        # Log interaction
        log_entry = InteractionLog(
            api_key_prefix=api_key_prefix,
            query=question,
            answer=answer,
            sources_used=json.dumps([s["document_title"] for s in sources]),
            latency_ms=latency_ms,
        )
        self.db.add(log_entry)
        self.db.commit()

        return {
            "answer": answer,
            "sources": sources,
            "query": question,
            "latency_ms": latency_ms,
        }

    # ── Delete a document ─────────────────────────────────
    def delete_document(self, doc_id: uuid.UUID) -> bool:
        """Remove a document and all its chunks from the store."""
        doc = self.db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            return False

        self.db.query(DocumentChunk).filter(DocumentChunk.document_id == doc_id).delete()
        self.db.delete(doc)
        self.db.commit()
        logger.info("document_deleted", doc_id=str(doc_id))
        return True
