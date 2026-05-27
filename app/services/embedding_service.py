from typing import Any

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException


class EmbeddingService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def get_embeddings(self) -> Any:
        provider = self.settings.embedding_provider.lower()
        try:
            if provider == "openai":
                from langchain_openai import OpenAIEmbeddings

                return OpenAIEmbeddings(
                    model=self.settings.embedding_model,
                    api_key=self.settings.openai_api_key,
                )
            if provider in {"huggingface", "local"}:
                from langchain_huggingface import HuggingFaceEmbeddings

                return HuggingFaceEmbeddings(model_name=self.settings.embedding_model)
            if provider == "google":
                from langchain_google_genai import GoogleGenerativeAIEmbeddings

                return GoogleGenerativeAIEmbeddings(model=self.settings.embedding_model)
        except Exception as exc:
            raise AppException(f"Embedding initialization failed: {exc}", "EMBEDDING_FAILED", status_code=500) from exc
        raise AppException("Unsupported embedding provider.", "EMBEDDING_FAILED", status_code=400)
