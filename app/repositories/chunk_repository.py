from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.database import get_database


class ChunkRepository:
    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self.db = db if db is not None else get_database()
        self.collection = self.db.chunks

    async def create_many(self, chunks: list[dict[str, Any]]) -> None:
        if chunks:
            await self.collection.insert_many(chunks)

    async def list_by_document(self, document_id: str) -> list[dict[str, Any]]:
        cursor = self.collection.find({"document_id": document_id}, {"_id": 0}).sort("chunk_index", 1)
        return [chunk async for chunk in cursor]

    async def delete_by_document(self, document_id: str) -> int:
        result = await self.collection.delete_many({"document_id": document_id})
        return result.deleted_count
