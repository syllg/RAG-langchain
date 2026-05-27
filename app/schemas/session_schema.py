from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.chat_schema import ChatMessageResponse


class CreateSessionRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace_id: str | None = None
    title: str | None = None


class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    workspace_id: str | None = None
    title: str
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    sessions: list[SessionResponse]


class SessionDetailResponse(SessionResponse):
    messages: list[ChatMessageResponse]
