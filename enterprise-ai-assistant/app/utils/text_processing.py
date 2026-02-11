"""Text processing utilities: chunking, sanitization, helpers."""

import re


def sanitize_input(text: str) -> str:
    """Basic input sanitization — remove null bytes and excessive whitespace."""
    text = text.replace("\x00", "")
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """Split text into overlapping chunks, respecting paragraph boundaries.

    Strategy:
      1. Split into paragraphs.
      2. Accumulate paragraphs into chunks up to `chunk_size` characters.
      3. Overlap by including trailing characters from the previous chunk.
    """
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current_chunk = ""

    for para in paragraphs:
        # If a single paragraph exceeds chunk_size, split it by sentences
        if len(para) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""
            sentence_chunks = _split_long_paragraph(para, chunk_size, overlap)
            chunks.extend(sentence_chunks)
            continue

        if len(current_chunk) + len(para) + 2 > chunk_size:
            chunks.append(current_chunk.strip())
            # Overlap: carry over the tail of the previous chunk
            if overlap > 0 and current_chunk:
                current_chunk = current_chunk[-overlap:] + "\n\n" + para
            else:
                current_chunk = para
        else:
            current_chunk = current_chunk + "\n\n" + para if current_chunk else para

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def _split_long_paragraph(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split a single long paragraph into sentence-based chunks."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) + 1 > chunk_size:
            if current:
                chunks.append(current.strip())
                current = current[-overlap:] + " " + sentence if overlap else sentence
            else:
                # Single sentence exceeds chunk_size — force split
                chunks.append(sentence[:chunk_size])
                current = sentence[chunk_size - overlap :] if overlap else ""
        else:
            current = current + " " + sentence if current else sentence

    if current.strip():
        chunks.append(current.strip())

    return chunks


def truncate_text(text: str, max_chars: int = 200) -> str:
    """Truncate text to a maximum number of characters with ellipsis."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "..."
