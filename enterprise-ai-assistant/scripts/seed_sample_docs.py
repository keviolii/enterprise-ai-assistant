"""Seed sample documents into the vector store.

Usage:
    python -m scripts.seed_sample_docs
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings  # noqa: E402
from app.core.logging_config import setup_logging  # noqa: E402
from app.models.database import SessionLocal, create_tables  # noqa: E402
from app.services.rag_pipeline import RAGPipeline  # noqa: E402

SAMPLE_DOCS_DIR = Path(__file__).resolve().parent.parent / "sample_docs"

DOCS = [
    {
        "title": "Company Policy Handbook",
        "file": "company_policy.md",
        "source": "internal/hr",
    },
    {
        "title": "New Employee Onboarding Guide",
        "file": "onboarding_guide.md",
        "source": "internal/hr",
    },
    {
        "title": "Engineering Technical Standards",
        "file": "tech_standards.md",
        "source": "internal/engineering",
    },
]


def main() -> None:
    setup_logging()
    settings = get_settings()
    print(f"Environment: {settings.app_env}")
    print(f"Database: {settings.database_url[:30]}...")
    print()

    create_tables()

    db = SessionLocal()
    try:
        pipeline = RAGPipeline(db)

        for doc_info in DOCS:
            filepath = SAMPLE_DOCS_DIR / doc_info["file"]
            if not filepath.exists():
                print(f"  SKIP  {doc_info['title']} — file not found: {filepath}")
                continue

            content = filepath.read_text(encoding="utf-8")
            print(f"  INDEX  {doc_info['title']} ({len(content)} chars)")

            pipeline.index_document(
                title=doc_info["title"],
                content=content,
                source=doc_info["source"],
            )
            print(f"    ✓  Indexed successfully")

        print("\nDone! All sample documents have been indexed.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
