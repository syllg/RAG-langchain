from app.services.ingestion_service import IngestionService


async def reindex_document(document_id: str) -> dict:
    return await IngestionService().reindex(document_id)
