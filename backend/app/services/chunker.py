from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    text: str
    page_number: int | None = None
    char_start: int | None = None
    char_end: int | None = None


def chunk_text(
    text: str,
    *,
    max_chars: int,
    overlap_chars: int,
    page_number: int | None = None,
) -> list[TextChunk]:
    cleaned = normalize_whitespace(text)
    if not cleaned:
        return []
    if max_chars <= 0:
        raise ValueError("max_chars must be greater than zero")
    if overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be greater than or equal to zero and less than max_chars")

    chunks: list[TextChunk] = []
    start = 0
    while start < len(cleaned):
        end = min(start + max_chars, len(cleaned))
        if end < len(cleaned):
            sentence_end = max(cleaned.rfind(". ", start, end), cleaned.rfind("\n", start, end))
            if sentence_end > start + max_chars // 2:
                end = sentence_end + 1
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(
                TextChunk(
                    chunk_index=len(chunks),
                    text=chunk,
                    page_number=page_number,
                    char_start=start,
                    char_end=end,
                )
            )
        if end >= len(cleaned):
            break
        start = max(0, end - overlap_chars)
    return chunks


def normalize_whitespace(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())

