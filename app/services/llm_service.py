from typing import Any

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException


class LLMService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def get_chat_model(self) -> Any:
        provider = self.settings.llm_provider.lower()
        try:
            if provider == "openai":
                from langchain_openai import ChatOpenAI

                return ChatOpenAI(
                    model=self.settings.chat_model,
                    temperature=self.settings.llm_temperature,
                    timeout=self.settings.llm_timeout_seconds,
                    api_key=self.settings.openai_api_key,
                )
            if provider == "anthropic":
                from langchain_anthropic import ChatAnthropic

                return ChatAnthropic(
                    model=self.settings.chat_model,
                    temperature=self.settings.llm_temperature,
                    timeout=self.settings.llm_timeout_seconds,
                    api_key=self.settings.anthropic_api_key,
                )
            if provider == "google":
                from langchain_google_genai import ChatGoogleGenerativeAI

                return ChatGoogleGenerativeAI(
                    model=self.settings.chat_model,
                    temperature=self.settings.llm_temperature,
                )
        except Exception as exc:
            raise AppException(f"LLM initialization failed: {exc}", "LLM_GENERATION_FAILED", status_code=500) from exc
        raise AppException("Unsupported LLM provider.", "LLM_GENERATION_FAILED", status_code=400)
