class ChunkingService:
    """Splits raw document text into retrieval-ready chunks."""

    def __init__(self, chunk_size: int = 800, overlap: int = 100) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text: str) -> list[str]:
        normalized = text.strip()
        if not normalized:
            return []

        chunks: list[str] = []
        start = 0
        text_length = len(normalized)

        while start < text_length:
            end = min(start + self.chunk_size, text_length)
            if end < text_length:
                split_at = normalized.rfind("\n\n", start, end)
                if split_at == -1:
                    split_at = normalized.rfind(" ", start, end)
                if split_at > start:
                    end = split_at

            chunk = normalized[start:end].strip()
            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            start = max(end - self.overlap, start + 1)

        return chunks
