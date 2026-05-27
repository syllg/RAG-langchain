from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.database import get_database


class RetrievalLogRepository:
    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self.db = db if db is not None else get_database()
        self.collection = self.db.retrieval_logs

    async def create(self, log: dict[str, Any]) -> dict[str, Any]:
        await self.collection.insert_one(log)
        return log

    async def list_recent(self, limit: int = 50) -> list[dict[str, Any]]:
        cursor = self.collection.find({}, {"_id": 0}).sort("created_at", -1).limit(limit)
        return [log async for log in cursor]
