from app.core.exceptions import AppException
from app.repositories.chat_repository import ChatRepository
from app.services.rag_chain_service import RAGChainService


class ChatService:
    def __init__(
        self,
        chat_repository: ChatRepository | None = None,
        rag_chain_service: RAGChainService | None = None,
    ):
        self.chat_repository = chat_repository or ChatRepository()
        self.rag_chain_service = rag_chain_service or RAGChainService()

    async def create_session(self, user_id: str, workspace_id: str | None, title: str | None = None) -> dict:
        return await self.chat_repository.create_session(user_id, workspace_id, title)

    async def answer(
        self,
        *,
        user_id: str,
        workspace_id: str | None,
        session_id: str | None,
        query: str,
        document_ids: list[str] | None,
    ) -> dict:
        session = await self._get_or_create_session(session_id, user_id, workspace_id, query)
        history = await self.chat_repository.list_messages(session["session_id"], limit=12)
        await self.chat_repository.add_message(session["session_id"], "user", query)
        result = await self.rag_chain_service.answer(
            query=query,
            user_id=user_id,
            workspace_id=workspace_id,
            document_ids=document_ids,
            chat_history=history,
        )
        await self.chat_repository.add_message(
            session["session_id"],
            "assistant",
            result["answer"],
            result["sources"],
        )
        return {"session_id": session["session_id"], **result}

    async def _get_or_create_session(
        self,
        session_id: str | None,
        user_id: str,
        workspace_id: str | None,
        query: str,
    ) -> dict:
        if not session_id:
            return await self.create_session(user_id, workspace_id, title=query[:80])
        session = await self.chat_repository.get_session(session_id)
        if not session:
            raise AppException("Chat session not found.", "SESSION_NOT_FOUND", status_code=404)
        if session["user_id"] != user_id or session.get("workspace_id") != workspace_id:
            raise AppException("Unauthorized access to chat session.", "UNAUTHORIZED_ACCESS", status_code=403)
        return session
