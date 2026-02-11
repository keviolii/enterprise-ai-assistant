"""FastAPI application entry point."""

import time
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.core.logging_config import setup_logging
from app.models.database import create_tables, engine

logger = structlog.get_logger()


# ── Lifespan ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(application: FastAPI):
    """Startup and shutdown lifecycle events."""
    setup_logging()
    settings = get_settings()
    logger.info(
        "application_startup",
        env=settings.app_env,
        llm_model=settings.llm_model,
        embedding_model=settings.embedding_model,
    )

    # Create database tables (including pgvector extension)
    create_tables()
    logger.info("database_tables_ready")

    yield

    # Shutdown
    engine.dispose()
    logger.info("application_shutdown")


# ── Application ───────────────────────────────────────────
app = FastAPI(
    title="Enterprise AI Assistant",
    description="AI-Powered Enterprise Assistant with RAG and Workflow Automation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log every request with timing information."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)

    logger.info(
        "http_request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
        client=request.client.host if request.client else "unknown",
    )
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler to prevent stack traces leaking to clients."""
    logger.error("unhandled_exception", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred. Please try again later."},
    )


# ── Register Routers ─────────────────────────────────────
from app.api.routes_docs import router as docs_router  # noqa: E402
from app.api.routes_health import router as health_router  # noqa: E402
from app.api.routes_query import router as query_router  # noqa: E402
from app.api.routes_workflows import router as workflows_router  # noqa: E402

app.include_router(health_router)
app.include_router(query_router)
app.include_router(docs_router)
app.include_router(workflows_router)


# ── Dev entry point ───────────────────────────────────────
if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_env == "development",
    )
