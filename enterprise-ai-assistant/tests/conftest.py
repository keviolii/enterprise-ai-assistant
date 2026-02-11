"""Pytest fixtures for the Enterprise AI Assistant test suite."""

import os
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# Set test environment BEFORE importing app
os.environ["APP_ENV"] = "testing"
os.environ["API_KEYS"] = "test-key-12345"
os.environ["OPENAI_API_KEY"] = "sk-test-fake-key"
os.environ["DATABASE_URL"] = os.environ.get(
    "DATABASE_URL", "postgresql://test_user:test_pass@localhost:5432/test_db"
)


@pytest.fixture(scope="session")
def mock_openai():
    """Mock OpenAI client for the entire test session."""
    mock_embedding = MagicMock()
    mock_embedding.data = [MagicMock(embedding=[0.1] * 1536, index=0)]

    mock_completion = MagicMock()
    mock_completion.choices = [
        MagicMock(message=MagicMock(content="This is a test answer based on the context."))
    ]

    with patch("app.services.embedding.OpenAI") as mock_embed_client, \
         patch("app.services.llm.OpenAI") as mock_llm_client:

        mock_embed_instance = MagicMock()
        mock_embed_instance.embeddings.create.return_value = mock_embedding
        mock_embed_client.return_value = mock_embed_instance

        mock_llm_instance = MagicMock()
        mock_llm_instance.chat.completions.create.return_value = mock_completion
        mock_llm_instance.models.retrieve.return_value = MagicMock()
        mock_llm_client.return_value = mock_llm_instance

        yield {
            "embed_client": mock_embed_instance,
            "llm_client": mock_llm_instance,
        }


@pytest.fixture(scope="session")
def client(mock_openai):
    """Create a FastAPI test client with mocked dependencies."""
    # Reset singletons
    import app.services.embedding as embed_mod
    import app.services.llm as llm_mod
    embed_mod._service = None
    llm_mod._service = None

    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers():
    """Return headers with a valid test API key."""
    return {"X-API-Key": "test-key-12345"}


@pytest.fixture
def bad_auth_headers():
    """Return headers with an invalid API key."""
    return {"X-API-Key": "invalid-key-99999"}
