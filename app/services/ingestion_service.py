from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.services.document_loader_service import DocumentLoaderService
from app.services.text_splitter_service import TextSplitterService
from app.services.vector_store_service import VectorStoreService
from app.utils.file_utils import build_storage_path, read_upload_file, sha256_bytes, validate_upload_metadata
from app.utils.text_utils import text_preview
from app.utils.token_utils import estimate_token_count

logger = get_logger(__name__)


class IngestionService:
    def __init__(
        self,
        settings: Settings | None = None,
        document_repository: DocumentRepository | None = None,
        chunk_repository: ChunkRepository | None = None,
        loader_service: DocumentLoaderService | None = None,
        splitter_service: TextSplitterService | None = None,
        vector_store_service: VectorStoreService | None = None,
    ):
        self.settings = settings or get_settings()
        self.document_repository = document_repository or DocumentRepository()
        self.chunk_repository = chunk_repository or ChunkRepository()
        self.loader_service = loader_service or DocumentLoaderService()
        self.splitter_service = splitter_service or TextSplitterService(self.settings)
        self.vector_store_service = vector_store_service or VectorStoreService(self.settings)

    async def upload_and_ingest(
        self,
        *,
        file: UploadFile,
        user_id: str,
        workspace_id: str | None,
        chunk_size: int | None = None,
        chunk_overlap: int | None = None,
    ) -> dict:
        file_type = validate_upload_metadata(file, self.settings)
        content = await read_upload_file(file, self.settings.max_upload_size_bytes)
        content_hash = sha256_bytes(content)
        duplicate = await self.document_repository.find_by_hash(content_hash, user_id, workspace_id)
        if duplicate:
            raise AppException("Duplicate document.", "DUPLICATE_DOCUMENT", status_code=409)

        self.settings.upload_dir.mkdir(parents=True, exist_ok=True)
        storage_path = build_storage_path(self.settings.upload_dir, file.filename or "upload")
        storage_path.write_bytes(content)

        now = datetime.now(UTC)
        document = {
            "document_id": f"doc_{uuid4().hex}",
            "filename": file.filename,
            "file_type": file_type,
            "file_size": len(content),
            "uploaded_by": user_id,
            "workspace_id": workspace_id,
            "status": "uploaded",
            "chunk_count": 0,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
            "content_hash": content_hash,
            "storage_path": str(storage_path),
            "created_at": now,
            "updated_at": now,
        }
        await self.document_repository.create(document)
        return await self.ingest_existing(document)

    async def ingest_existing(self, document: dict) -> dict:
        document_id = document["document_id"]
        chunk_size = document.get("chunk_size")
        chunk_overlap = document.get("chunk_overlap")
        logger.info("document ingestion started", extra={"document_id": document_id, "chunk_size": chunk_size, "chunk_overlap": chunk_overlap})
        try:
            await self.document_repository.update_status(document_id, "processing")
            docs = self.loader_service.load(Path(document["storage_path"]), document["file_type"])

            splitter = self.splitter_service
            if chunk_size is not None or chunk_overlap is not None:
                splitter = TextSplitterService(self.settings, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

            chunks = splitter.split(
                docs,
                document_id=document_id,
                user_id=document["uploaded_by"],
                workspace_id=document.get("workspace_id"),
                filename=document["filename"],
            )
            point_ids = self.vector_store_service.add_documents(chunks)
            chunk_docs = []
            for index, chunk in enumerate(chunks):
                chunk_docs.append(
                    {
                        "chunk_id": f"chunk_{uuid4().hex}",
                        "document_id": document_id,
                        "chunk_index": chunk.metadata["chunk_index"],
                        "page": chunk.metadata.get("page"),
                        "text": chunk.page_content,
                        "text_preview": text_preview(chunk.page_content, limit=800),
                        "token_count": estimate_token_count(chunk.page_content),
                        "qdrant_point_id": point_ids[index] if index < len(point_ids) else None,
                    }
                )
            await self.chunk_repository.delete_by_document(document_id)
            await self.chunk_repository.create_many(chunk_docs)
            await self.document_repository.update_status(document_id, "indexed", chunk_count=len(chunks))
            indexed = await self.document_repository.get(document_id)
            logger.info("document ingestion finished", extra={"document_id": document_id, "chunks": len(chunks)})
            return indexed or document
        except AppException as exc:
            await self.document_repository.update_status(document_id, "failed", error_message=exc.message)
            logger.exception("document ingestion failed", extra={"document_id": document_id})
            raise
        except Exception as exc:
            await self.document_repository.update_status(document_id, "failed", error_message=str(exc))
            logger.exception("document ingestion failed", extra={"document_id": document_id})
            raise AppException("Document processing failed.", "DOCUMENT_VALIDATION_FAILED", status_code=500) from exc

    async def reindex(self, document_id: str, chunk_size: int | None = None, chunk_overlap: int | None = None) -> dict:
        document = await self.document_repository.get(document_id)
        if not document:
            raise AppException("Document not found.", "DOCUMENT_NOT_FOUND", status_code=404)
        if chunk_size is not None:
            document["chunk_size"] = chunk_size
        if chunk_overlap is not None:
            document["chunk_overlap"] = chunk_overlap
        self.vector_store_service.delete_by_document_id(document_id)
        return await self.ingest_existing(document)

    async def delete(self, document_id: str) -> None:
        self.vector_store_service.delete_by_document_id(document_id)
        await self.chunk_repository.delete_by_document(document_id)
        deleted = await self.document_repository.delete(document_id)
        if not deleted:
            raise AppException("Document not found.", "DOCUMENT_NOT_FOUND", status_code=404)
