"""OpenAI LLM completion service."""

import structlog
from openai import OpenAI

from app.config import get_settings

logger = structlog.get_logger()

SYSTEM_PROMPT = """You are an Enterprise AI Assistant. Your role is to answer questions accurately
based on the provided context from internal company documents.

Rules:
1. Only answer based on the provided context. If the context doesn't contain enough information,
   say so clearly — do not fabricate answers.
2. Cite which document(s) your answer comes from when possible.
3. Be concise, professional, and helpful.
4. If the question is outside the scope of the provided context, politely explain that you can
   only answer questions based on indexed company documents."""


class LLMService:
    """Handles chat completions via OpenAI."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model

    def generate_answer(self, question: str, context_chunks: list[dict]) -> str:
        """Generate an answer given a question and retrieved context chunks.

        Each chunk dict should have keys: 'content', 'document_title', 'chunk_index'.
        """
        # Build context block
        context_parts: list[str] = []
        for i, chunk in enumerate(context_chunks, 1):
            context_parts.append(
                f"[Source {i}: {chunk['document_title']} — chunk {chunk['chunk_index']}]\n"
                f"{chunk['content']}"
            )
        context_block = "\n\n---\n\n".join(context_parts) if context_parts else "(no context available)"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Context:\n{context_block}\n\n"
                    f"Question: {question}\n\n"
                    "Provide a clear, concise answer based on the context above."
                ),
            },
        ]

        logger.info("llm_request", model=self.model, context_chunks=len(context_chunks))

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.2,
            max_tokens=1024,
        )

        return response.choices[0].message.content.strip()

    def generate_report_summary(self, topic: str, context_chunks: list[dict], max_length: int) -> str:
        """Generate a report-style summary on a topic from relevant context."""
        context_parts = [chunk["content"] for chunk in context_chunks]
        context_block = "\n\n".join(context_parts) if context_parts else "(no context available)"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Based on the following internal documents, write a professional report summary "
                    f"on the topic: '{topic}'.\n\n"
                    f"Context:\n{context_block}\n\n"
                    f"Target length: approximately {max_length} words.\n"
                    "Format with clear sections and actionable insights."
                ),
            },
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            max_tokens=min(max_length * 2, 4096),
        )

        return response.choices[0].message.content.strip()

    def health_check(self) -> bool:
        """Quick check that the OpenAI API is reachable."""
        try:
            self.client.models.retrieve(self.model)
            return True
        except Exception:
            return False


# Singleton
_service: LLMService | None = None


def get_llm_service() -> LLMService:
    global _service
    if _service is None:
        _service = LLMService()
    return _service
