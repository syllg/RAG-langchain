from typing import Any

from langchain_core.documents import Document
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.services.embedding_service import EmbeddingService


class VectorStoreService:
    def __init__(
        self,
        settings: Settings | None = None,
        embedding_service: EmbeddingService | None = None,
    ):
        self.settings = settings or get_settings()
        self.embedding_service = embedding_service or EmbeddingService(self.settings)
        self._client: QdrantClient | None = None
        self._vector_store: Any | None = None

    @property
    def client(self) -> QdrantClient:
        if self._client is None:
            self._client = QdrantClient(url=self.settings.qdrant_url, api_key=self.settings.qdrant_api_key)
        return self._client

    def get_vector_store(self) -> Any:
        if self._vector_store is None:
            from langchain_qdrant import QdrantVectorStore

            self.ensure_collection()
            self._vector_store = QdrantVectorStore(
                client=self.client,
                collection_name=self.settings.qdrant_collection_name,
                embedding=self.embedding_service.get_embeddings(),
            )
        return self._vector_store

    def ensure_collection(self) -> None:
        collection_name = self.settings.qdrant_collection_name
        existing = [collection.name for collection in self.client.get_collections().collections]
        if collection_name in existing:
            return
        self.client.create_collection(
            collection_name=collection_name,
            vectors_config=qdrant_models.VectorParams(
                size=self.settings.embedding_dimension,
                distance=qdrant_models.Distance.COSINE,
            ),
        )

    def add_documents(self, chunks: list[Document]) -> list[str]:
        try:
            ids = self.get_vector_store().add_documents(chunks)
            return [str(item) for item in ids]
        except Exception as exc:
            raise AppException(f"Vector indexing failed: {exc}", "VECTOR_INDEXING_FAILED", status_code=500) from exc

    def delete_by_document_id(self, document_id: str) -> None:
        flt = qdrant_models.Filter(
            must=[qdrant_models.FieldCondition(key="metadata.document_id", match=qdrant_models.MatchValue(value=document_id))]
        )
        self.client.delete(
            collection_name=self.settings.qdrant_collection_name,
            points_selector=qdrant_models.FilterSelector(filter=flt),
        )

    def collection_stats(self) -> dict[str, Any]:
        info = self.client.get_collection(self.settings.qdrant_collection_name)
        return {
            "collection_name": self.settings.qdrant_collection_name,
            "points_count": info.points_count,
            "vectors_count": info.vectors_count,
            "status": str(info.status),
        }
