import re
from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.document_chunk import DocumentChunk


class RetrievalService:
    """Simple keyword-overlap retrieval against stored document chunks."""

    def retrieve(self, db: Session, query: str, top_k: int = 5) -> list[DocumentChunk]:
        query_terms = self._tokenize(query)
        if not query_terms:
            return []

        chunks = list(db.scalars(select(DocumentChunk).order_by(DocumentChunk.id.asc())))
        scored_chunks = [
            (chunk, self._score_chunk(chunk.content, query_terms))
            for chunk in chunks
        ]
        ranked_chunks = sorted(
            scored_chunks,
            key=lambda item: (item[1], -item[0].id),
            reverse=True,
        )
        return [chunk for chunk, score in ranked_chunks if score > 0][:top_k]

    def _score_chunk(self, content: str, query_terms: list[str]) -> int:
        chunk_terms = Counter(self._tokenize(content))
        return sum(chunk_terms[term] for term in query_terms)

    def _tokenize(self, text: str) -> list[str]:
        return re.findall(r"[a-zA-Z0-9_]+", text.lower())
