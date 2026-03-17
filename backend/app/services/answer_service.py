from backend.app.services.local_llm_service import LocalLLMService


class AnswerService:
    """Builds assistant responses from retrieved context and a local LLM."""

    def __init__(self, llm_service: LocalLLMService | None = None) -> None:
        self.llm_service = llm_service or LocalLLMService()

    def answer(self, question: str, context_chunks: list[str]) -> str:
        context_text = "\n\n".join(
            f"Chunk {index + 1}:\n{chunk}" for index, chunk in enumerate(context_chunks)
        )
        prompt = (
            "You are a helpful RAG assistant. Answer the user's question using the provided context. "
            "If the context is insufficient, say that clearly and answer cautiously.\n\n"
            f"Context:\n{context_text or 'No relevant context found.'}\n\n"
            f"Question:\n{question}"
        )
        return self.llm_service.generate_response(prompt)
