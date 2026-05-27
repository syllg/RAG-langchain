from fastapi import APIRouter, Depends

from app.core.security import require_api_key
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

router = APIRouter(tags=["chat"], dependencies=[Depends(require_api_key)])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    response = await ChatService().answer(
        user_id=request.user_id,
        workspace_id=request.workspace_id,
        session_id=request.session_id,
        query=request.query,
        document_ids=request.document_ids,
    )
    return ChatResponse(**response)
