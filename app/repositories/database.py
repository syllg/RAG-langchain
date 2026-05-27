from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import Settings, get_settings

_client: AsyncIOMotorClient | None = None


def get_mongo_client(settings: Settings | None = None) -> AsyncIOMotorClient:
    global _client
    if _client is None:
        resolved = settings or get_settings()
        _client = AsyncIOMotorClient(resolved.mongodb_uri)
    return _client


def get_database(settings: Settings | None = None) -> AsyncIOMotorDatabase:
    resolved = settings or get_settings()
    return get_mongo_client(resolved)[resolved.mongodb_db]


async def close_mongo_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
