from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.core.security import require_api_key
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.document_schema import (
    DocumentChunkResponse,
    DocumentListResponse,
    DocumentResponse,
    UploadDocumentResponse,
)
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/documents", tags=["documents"], dependencies=[Depends(require_api_key)])


@router.post("/upload", response_model=UploadDocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    workspace_id: str | None = Form(default=None),
    chunk_size: int | None = Form(default=None, ge=100, le=8000),
    chunk_overlap: int | None = Form(default=None, ge=0, le=2000),
) -> UploadDocumentResponse:
    document = await IngestionService().upload_and_ingest(
        file=file,
        user_id=user_id,
        workspace_id=workspace_id,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return UploadDocumentResponse(document=DocumentResponse(**document))


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    user_id: str | None = Query(default=None),
    workspace_id: str | None = Query(default=None),
) -> DocumentListResponse:
    documents = await DocumentRepository().list(user_id=user_id, workspace_id=workspace_id)
    return DocumentListResponse(documents=[DocumentResponse(**doc) for doc in documents])


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str) -> DocumentResponse:
    document = await DocumentRepository().get(document_id)
    if not document:
        from app.core.exceptions import AppException

        raise AppException("Document not found.", "DOCUMENT_NOT_FOUND", status_code=404)
    return DocumentResponse(**document)


@router.delete("/{document_id}", status_code=204)
async def delete_document(document_id: str) -> None:
    await IngestionService().delete(document_id)


@router.post("/{document_id}/reindex", response_model=DocumentResponse)
async def reindex_document(
    document_id: str,
    chunk_size: int | None = Form(default=None, ge=100, le=8000),
    chunk_overlap: int | None = Form(default=None, ge=0, le=2000),
) -> DocumentResponse:
    document = await IngestionService().reindex(document_id, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return DocumentResponse(**document)


@router.get("/{document_id}/chunks", response_model=list[DocumentChunkResponse])
async def list_document_chunks(document_id: str) -> list[DocumentChunkResponse]:
    chunks = await ChunkRepository().list_by_document(document_id)
    return [DocumentChunkResponse(**chunk) for chunk in chunks]
