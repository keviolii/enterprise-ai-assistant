"""Tests for RAG pipeline utilities and text processing."""

from app.utils.text_processing import chunk_text, sanitize_input, truncate_text


class TestSanitizeInput:
    def test_removes_null_bytes(self):
        assert "\x00" not in sanitize_input("hello\x00world")

    def test_normalizes_whitespace(self):
        result = sanitize_input("hello    world")
        assert result == "hello world"

    def test_normalizes_newlines(self):
        result = sanitize_input("a\n\n\n\n\nb")
        assert result == "a\n\nb"

    def test_strips_leading_trailing(self):
        result = sanitize_input("  hello  ")
        assert result == "hello"


class TestChunkText:
    def test_empty_text(self):
        assert chunk_text("") == []

    def test_short_text(self):
        chunks = chunk_text("Short text.", chunk_size=1000)
        assert len(chunks) == 1
        assert chunks[0] == "Short text."

    def test_multiple_paragraphs(self):
        text = "Paragraph one.\n\nParagraph two.\n\nParagraph three."
        chunks = chunk_text(text, chunk_size=30, overlap=0)
        assert len(chunks) >= 2

    def test_overlap(self):
        text = "First paragraph content here.\n\nSecond paragraph content here."
        chunks = chunk_text(text, chunk_size=35, overlap=10)
        assert len(chunks) >= 2

    def test_long_paragraph_split(self):
        long_para = "This is a sentence. " * 100
        chunks = chunk_text(long_para, chunk_size=100, overlap=20)
        assert len(chunks) > 1


class TestTruncateText:
    def test_short_text_unchanged(self):
        assert truncate_text("hello", 200) == "hello"

    def test_long_text_truncated(self):
        result = truncate_text("a " * 200, 50)
        assert len(result) <= 54  # 50 + "..."
        assert result.endswith("...")
