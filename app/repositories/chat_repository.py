from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.database import get_database


class ChatRepository:
    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self.db = db if db is not None else get_database()
        self.sessions = self.db.chat_sessions
        self.messages = self.db.chat_messages

    async def create_session(self, user_id: str, workspace_id: str | None, title: str | None = None) -> dict[str, Any]:
        now = datetime.now(UTC)
        session = {
            "session_id": f"session_{uuid4().hex}",
            "user_id": user_id,
            "workspace_id": workspace_id,
            "title": title or "New chat",
            "created_at": now,
            "updated_at": now,
        }
        await self.sessions.insert_one(session)
        return session

    async def get_session(self, session_id: str) -> dict[str, Any] | None:
        return await self.sessions.find_one({"session_id": session_id}, {"_id": 0})

    async def list_sessions(self, user_id: str | None = None, workspace_id: str | None = None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {}
        if user_id:
            query["user_id"] = user_id
        if workspace_id:
            query["workspace_id"] = workspace_id
        cursor = self.sessions.find(query, {"_id": 0}).sort("updated_at", -1)
        return [session async for session in cursor]

    async def delete_session(self, session_id: str) -> int:
        await self.messages.delete_many({"session_id": session_id})
        result = await self.sessions.delete_one({"session_id": session_id})
        return result.deleted_count

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        now = datetime.now(UTC)
        message = {
            "message_id": f"msg_{uuid4().hex}",
            "session_id": session_id,
            "role": role,
            "content": content,
            "sources": sources or [],
            "created_at": now,
        }
        await self.messages.insert_one(message)
        await self.sessions.update_one({"session_id": session_id}, {"$set": {"updated_at": now}})
        return message

    async def list_messages(self, session_id: str, limit: int = 20) -> list[dict[str, Any]]:
        cursor = self.messages.find({"session_id": session_id}, {"_id": 0}).sort("created_at", -1).limit(limit)
        messages = [message async for message in cursor]
        return list(reversed(messages))
