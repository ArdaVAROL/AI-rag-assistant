from openai import OpenAI

from backend.app.core.config import settings


class LocalLLMService:
    """Small wrapper around the OpenAI SDK configured for a local Ollama server."""

    def __init__(self) -> None:
        self.client = OpenAI(
            base_url=settings.ollama_base_url,
            api_key=settings.ollama_api_key,
        )
        self.model = settings.ollama_model

    def generate_response(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You answer questions using retrieved local document context.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )
        return (response.choices[0].message.content or "").strip()
