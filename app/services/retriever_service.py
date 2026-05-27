from typing import Any

from langchain_core.documents import Document
from qdrant_client.http import models as qdrant_models

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.services.vector_store_service import VectorStoreService


class RetrieverService:
    def __init__(
        self,
        settings: Settings | None = None,
        vector_store_service: VectorStoreService | None = None,
    ):
        self.settings = settings or get_settings()
        self.vector_store_service = vector_store_service or VectorStoreService(self.settings)

    def build_filter(
        self,
        *,
        document_ids: list[str] | None = None,
    ) -> qdrant_models.Filter | None:
        if document_ids:
            return qdrant_models.Filter(
                must=[
                    qdrant_models.FieldCondition(
                        key="metadata.document_id",
                        match=qdrant_models.MatchAny(any=document_ids),
                    )
                ]
            )
        return None

    def retrieve(
        self,
        query: str,
        *,
        user_id: str,
        workspace_id: str | None,
        document_ids: list[str] | None = None,
        top_k: int | None = None,
    ) -> list[tuple[Document, float | None]]:
        try:
            vector_store = self.vector_store_service.get_vector_store()
            docs_with_scores = vector_store.similarity_search_with_score(
                query,
                k=top_k or self.settings.retrieval_top_k,
                filter=self.build_filter(document_ids=document_ids),
            )
            if self.settings.retrieval_score_threshold is None:
                return [(doc, float(score) if score is not None else None) for doc, score in docs_with_scores]
            return [
                (doc, float(score) if score is not None else None)
                for doc, score in docs_with_scores
                if score is not None and float(score) >= self.settings.retrieval_score_threshold
            ]
        except Exception as exc:
            raise AppException(f"Retrieval failed: {exc}", "RETRIEVAL_FAILED", status_code=500) from exc
