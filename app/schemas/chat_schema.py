from datetime import datetime

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    document_id: str | None = None
    filename: str | None = None
    page: int | None = None
    chunk_index: int | None = None
    source: str | None = None
    score: float | None = None


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace_id: str | None = None
    session_id: str | None = None
    query: str = Field(min_length=1)
    document_ids: list[str] | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: list[SourceCitation]
    rewritten_query: str | None = None
    created_at: datetime


class ChatMessageResponse(BaseModel):
    message_id: str
    session_id: str
    role: str
    content: str
    sources: list[SourceCitation] = []
    created_at: datetime
