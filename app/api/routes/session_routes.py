from fastapi import APIRouter, Depends, Query

from app.core.exceptions import AppException
from app.core.security import require_api_key
from app.repositories.chat_repository import ChatRepository
from app.schemas.chat_schema import ChatMessageResponse
from app.schemas.session_schema import CreateSessionRequest, SessionDetailResponse, SessionListResponse, SessionResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat/sessions", tags=["sessions"], dependencies=[Depends(require_api_key)])


@router.post("", response_model=SessionResponse)
async def create_session(request: CreateSessionRequest) -> SessionResponse:
    session = await ChatService().create_session(request.user_id, request.workspace_id, request.title)
    return SessionResponse(**session)


@router.get("", response_model=SessionListResponse)
async def list_sessions(
    user_id: str | None = Query(default=None),
    workspace_id: str | None = Query(default=None),
) -> SessionListResponse:
    sessions = await ChatRepository().list_sessions(user_id=user_id, workspace_id=workspace_id)
    return SessionListResponse(sessions=[SessionResponse(**session) for session in sessions])


@router.get("/{session_id}", response_model=SessionDetailResponse)
async def get_session(session_id: str) -> SessionDetailResponse:
    repository = ChatRepository()
    session = await repository.get_session(session_id)
    if not session:
        raise AppException("Chat session not found.", "SESSION_NOT_FOUND", status_code=404)
    messages = await repository.list_messages(session_id, limit=100)
    return SessionDetailResponse(
        **session,
        messages=[ChatMessageResponse(**message) for message in messages],
    )


@router.delete("/{session_id}", status_code=204)
async def delete_session(session_id: str) -> None:
    deleted = await ChatRepository().delete_session(session_id)
    if not deleted:
        raise AppException("Chat session not found.", "SESSION_NOT_FOUND", status_code=404)
