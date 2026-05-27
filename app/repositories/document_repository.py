from datetime import UTC, datetime
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.database import get_database


class DocumentRepository:
    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self.db = db if db is not None else get_database()
        self.collection = self.db.documents

    async def create(self, document: dict[str, Any]) -> dict[str, Any]:
        await self.collection.insert_one(document)
        return document

    async def get(self, document_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"document_id": document_id}, {"_id": 0})

    async def find_by_hash(self, content_hash: str, user_id: str, workspace_id: str | None) -> dict[str, Any] | None:
        return await self.collection.find_one(
            {"content_hash": content_hash, "uploaded_by": user_id, "workspace_id": workspace_id},
            {"_id": 0},
        )

    async def list(self, user_id: str | None = None, workspace_id: str | None = None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {}
        if user_id:
            query["uploaded_by"] = user_id
        if workspace_id:
            query["workspace_id"] = workspace_id
        cursor = self.collection.find(query, {"_id": 0}).sort("created_at", -1)
        return [doc async for doc in cursor]

    async def update_status(
        self,
        document_id: str,
        status: str,
        *,
        chunk_count: int | None = None,
        error_message: str | None = None,
    ) -> None:
        update: dict[str, Any] = {"status": status, "updated_at": datetime.now(UTC)}
        if chunk_count is not None:
            update["chunk_count"] = chunk_count
        if error_message is not None:
            update["error_message"] = error_message
        await self.collection.update_one({"document_id": document_id}, {"$set": update})

    async def delete(self, document_id: str) -> int:
        result = await self.collection.delete_one({"document_id": document_id})
        return result.deleted_count
