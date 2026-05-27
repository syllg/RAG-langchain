from datetime import UTC, datetime
from time import perf_counter
from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage, HumanMessage

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.repositories.retrieval_log_repository import RetrievalLogRepository
from app.services.llm_service import LLMService
from app.services.prompt_service import PromptService
from app.services.retriever_service import RetrieverService
from app.utils.citation_utils import build_citations, format_documents
from app.utils.token_utils import estimate_token_count


class RAGChainService:
    def __init__(
        self,
        settings: Settings | None = None,
        retriever_service: RetrieverService | None = None,
        llm_service: LLMService | None = None,
        prompt_service: PromptService | None = None,
        retrieval_log_repository: RetrievalLogRepository | None = None,
    ):
        self.settings = settings or get_settings()
        self.retriever_service = retriever_service or RetrieverService(self.settings)
        self.llm_service = llm_service or LLMService(self.settings)
        self.prompt_service = prompt_service or PromptService()
        self.retrieval_log_repository = retrieval_log_repository or RetrievalLogRepository()

    def _history_messages(self, history: list[dict[str, Any]]) -> list[HumanMessage | AIMessage]:
        messages: list[HumanMessage | AIMessage] = []
        for item in history:
            if item.get("role") == "user":
                messages.append(HumanMessage(content=item.get("content", "")))
            elif item.get("role") == "assistant":
                messages.append(AIMessage(content=item.get("content", "")))
        return messages

    def _rewrite_query(self, query: str, history: list[dict[str, Any]]) -> str:
        if not history:
            return query
        chain = self.prompt_service.contextualize_prompt() | self.llm_service.get_chat_model() | StrOutputParser()
        rewritten = chain.invoke({"input": query, "chat_history": self._history_messages(history)})
        return rewritten.strip() or query

    async def answer(
        self,
        *,
        query: str,
        user_id: str,
        workspace_id: str | None,
        document_ids: list[str] | None,
        chat_history: list[dict[str, Any]],
    ) -> dict[str, Any]:
        started = perf_counter()
        try:
            rewritten_query = self._rewrite_query(query, chat_history)
            docs_with_scores = self.retriever_service.retrieve(
                rewritten_query,
                user_id=user_id,
                workspace_id=workspace_id,
                document_ids=document_ids,
            )
            docs = [doc for doc, _ in docs_with_scores]
            sources = build_citations(docs_with_scores)

            if not docs:
                answer = "Informasi tersebut tidak ditemukan dalam dokumen yang tersedia."
            else:
                context = format_documents(docs)
                chain = self.prompt_service.answer_prompt() | self.llm_service.get_chat_model() | StrOutputParser()
                answer = chain.invoke({"context": context, "question": query}).strip()
                if not answer:
                    answer = "Informasi tersebut tidak ditemukan dalam dokumen yang tersedia."

            latency_ms = int((perf_counter() - started) * 1000)
            retrieved_chunks = [
                {
                    "document_id": doc.metadata.get("document_id"),
                    "filename": doc.metadata.get("filename"),
                    "page": doc.metadata.get("page"),
                    "chunk_index": doc.metadata.get("chunk_index"),
                    "score": score,
                    "token_estimate": estimate_token_count(doc.page_content),
                }
                for doc, score in docs_with_scores
            ]
            await self.retrieval_log_repository.create(
                {
                    "query": query,
                    "rewritten_query": rewritten_query if rewritten_query != query else None,
                    "retrieved_chunks": retrieved_chunks,
                    "selected_context_count": len(docs),
                    "llm_model": self.settings.chat_model,
                    "latency_ms": latency_ms,
                    "created_at": datetime.now(UTC),
                }
            )
            return {
                "answer": answer,
                "sources": sources,
                "rewritten_query": rewritten_query if rewritten_query != query else None,
                "created_at": datetime.now(UTC),
            }
        except AppException:
            raise
        except Exception as exc:
            raise AppException(f"LLM generation failed: {exc}", "LLM_GENERATION_FAILED", status_code=500) from exc
