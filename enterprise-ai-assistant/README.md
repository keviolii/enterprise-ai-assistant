# 🤖 AI-Powered Enterprise Assistant (RAG + Workflow Automation)

> A production-style AI assistant that answers internal company questions and automates simple workflows using secure, scalable AI services.

## Tech Stack

- **Python 3.11+** / FastAPI
- **OpenAI GPT** (LLM for question answering)
- **PostgreSQL + pgvector** (vector store for document embeddings)
- **Docker & Docker Compose** (containerized deployment)
- **GitHub Actions** (CI/CD pipeline)

## Features

- **RAG Document Q&A Pipeline** — Indexes internal documents into a vector store, retrieves relevant context, and generates accurate answers via LLM
- **REST API** — Clean, versioned API endpoints for querying, document management, and workflow automation
- **Workflow Automation** — Supports ticket creation and report summary generation
- **Security** — API key authentication, request logging, rate limiting, input sanitization
- **Observability** — Structured logging, interaction history, health checks

## Project Structure

```
enterprise-ai-assistant/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration & environment variables
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes_query.py     # /api/v1/query - RAG Q&A endpoints
│   │   ├── routes_docs.py      # /api/v1/documents - Document management
│   │   ├── routes_workflows.py # /api/v1/workflows - Ticket & report automation
│   │   └── routes_health.py    # /api/v1/health - Health & readiness checks
│   ├── core/
│   │   ├── __init__.py
│   │   ├── security.py         # API key auth, rate limiting
│   │   └── logging_config.py   # Structured logging setup
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py          # Pydantic request/response models
│   │   └── database.py         # SQLAlchemy + pgvector models & session
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rag_pipeline.py     # Document indexing, retrieval, answer generation
│   │   ├── embedding.py        # OpenAI embedding service
│   │   ├── llm.py              # OpenAI LLM completion service
│   │   └── workflow.py         # Ticket creation & report summarization
│   └── utils/
│       ├── __init__.py
│       └── text_processing.py  # Chunking, sanitization, text utilities
├── tests/
│   ├── __init__.py
│   ├── test_api.py             # API endpoint tests
│   ├── test_rag.py             # RAG pipeline tests
│   └── conftest.py             # Pytest fixtures
├── scripts/
│   └── seed_sample_docs.py     # Script to load sample documents
├── sample_docs/
│   ├── company_policy.md       # Sample: company policies
│   ├── onboarding_guide.md     # Sample: onboarding guide
│   └── tech_standards.md       # Sample: technical standards
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI/CD pipeline
├── .env.example                # Environment variable template
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Quick Start

### 1. Clone & Configure

```bash
git clone https://github.com/yourusername/enterprise-ai-assistant.git
cd enterprise-ai-assistant
cp .env.example .env
# Edit .env with your OpenAI API key and DB credentials
```

### 2. Run with Docker (Recommended)

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`. Docs at `http://localhost:8000/docs`.

### 3. Run Locally (Development)

```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Start PostgreSQL (with pgvector extension) separately, then:
python -m app.main
```

### 4. Seed Sample Documents

```bash
# With Docker:
docker-compose exec api python -m scripts.seed_sample_docs

# Locally:
python -m scripts.seed_sample_docs
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/query` | Ask a question (RAG pipeline) |
| `POST` | `/api/v1/documents` | Upload/index a document |
| `GET` | `/api/v1/documents` | List indexed documents |
| `DELETE`| `/api/v1/documents/{id}` | Remove a document |
| `POST` | `/api/v1/workflows/ticket` | Create a support ticket |
| `POST` | `/api/v1/workflows/report` | Generate a report summary |
| `GET` | `/api/v1/workflows/tickets` | List all tickets |
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/health/ready` | Readiness check (DB + LLM) |

All endpoints (except health) require the `X-API-Key` header.

## Environment Variables

See `.env.example` for the full list. Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | — |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `API_KEYS` | Comma-separated valid API keys | — |
| `RATE_LIMIT_RPM` | Requests per minute per key | `60` |
| `EMBEDDING_MODEL` | OpenAI embedding model | `text-embedding-3-small` |
| `LLM_MODEL` | OpenAI chat model | `gpt-4o-mini` |
| `CHUNK_SIZE` | Document chunk size (chars) | `1000` |
| `CHUNK_OVERLAP` | Chunk overlap (chars) | `200` |
| `TOP_K_RESULTS` | Number of chunks to retrieve | `5` |

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=term-missing
```

## License

MIT
