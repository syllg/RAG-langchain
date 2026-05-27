from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

DocumentStatus = Literal["uploaded", "processing", "indexed", "failed"]


class DocumentBase(BaseModel):
    document_id: str
    filename: str
    file_type: str
    file_size: int
    uploaded_by: str
    workspace_id: str | None = None
    status: DocumentStatus
    chunk_count: int = 0
    chunk_size: int | None = None
    chunk_overlap: int | None = None
    created_at: datetime
    updated_at: datetime


class DocumentResponse(DocumentBase):
    content_hash: str | None = None
    error_message: str | None = None


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


class DocumentChunkResponse(BaseModel):
    chunk_id: str
    document_id: str
    chunk_index: int
    page: int | None = None
    text: str
    text_preview: str
    token_count: int
    qdrant_point_id: str | None = None


class UploadDocumentResponse(BaseModel):
    document: DocumentResponse
    message: str = Field(default="Document uploaded and indexed.")
