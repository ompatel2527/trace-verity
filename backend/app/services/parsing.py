from dataclasses import dataclass

import fitz
import trafilatura
from bs4 import BeautifulSoup

from app.services.chunker import TextChunk, chunk_text, normalize_whitespace


@dataclass(frozen=True)
class ParsedDocument:
    title: str | None
    text: str
    chunks: list[TextChunk]
    content_type: str


class DocumentParser:
    def __init__(self, max_chunk_chars: int, overlap_chars: int) -> None:
        self.max_chunk_chars = max_chunk_chars
        self.overlap_chars = overlap_chars

    def parse(self, content: bytes, content_type: str, url: str) -> ParsedDocument:
        if "pdf" in content_type.lower() or url.lower().endswith(".pdf"):
            return self.parse_pdf(content)
        return self.parse_html(content, content_type or "text/html")

    def parse_html(self, content: bytes, content_type: str = "text/html") -> ParsedDocument:
        html = content.decode("utf-8", errors="replace")
        extracted = trafilatura.extract(html, include_comments=False, include_tables=False)
        soup = BeautifulSoup(html, "html.parser")
        title = normalize_whitespace(soup.title.string) if soup.title and soup.title.string else None
        if extracted is None:
            for element in soup(["script", "style", "noscript"]):
                element.decompose()
            extracted = soup.get_text(" ")
        text = normalize_whitespace(extracted)
        return ParsedDocument(
            title=title,
            text=text,
            chunks=chunk_text(
                text,
                max_chars=self.max_chunk_chars,
                overlap_chars=self.overlap_chars,
            ),
            content_type=content_type,
        )

    def parse_pdf(self, content: bytes) -> ParsedDocument:
        document = fitz.open(stream=content, filetype="pdf")
        chunks: list[TextChunk] = []
        page_texts: list[str] = []
        for page_index, page in enumerate(document, start=1):
            page_text = normalize_whitespace(page.get_text("text"))
            page_texts.append(page_text)
            page_chunks = chunk_text(
                page_text,
                max_chars=self.max_chunk_chars,
                overlap_chars=self.overlap_chars,
                page_number=page_index,
            )
            for page_chunk in page_chunks:
                chunks.append(
                    TextChunk(
                        chunk_index=len(chunks),
                        text=page_chunk.text,
                        page_number=page_chunk.page_number,
                        char_start=page_chunk.char_start,
                        char_end=page_chunk.char_end,
                    )
                )
        metadata_title = document.metadata.get("title") if document.metadata else None
        return ParsedDocument(
            title=normalize_whitespace(metadata_title) if metadata_title else None,
            text=normalize_whitespace(" ".join(page_texts)),
            chunks=chunks,
            content_type="application/pdf",
        )

