from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, Query

from app.core.config import Settings, get_settings
from app.core.security import require_api_key
from app.repositories.database import get_database
from app.repositories.document_repository import DocumentRepository
from app.repositories.retrieval_log_repository import RetrievalLogRepository
from app.schemas.monitoring_schema import HealthResponse, RetrievalLogResponse
from app.services.evaluation_service import EvaluationService
from app.services.vector_store_service import VectorStoreService

router = APIRouter(prefix="/monitoring", tags=["monitoring"], dependencies=[Depends(require_api_key)])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    dependencies = {"mongo": "unknown", "qdrant": "unknown"}
    try:
        await get_database(settings).command("ping")
        dependencies["mongo"] = "ok"
    except Exception:
        dependencies["mongo"] = "unavailable"
    try:
        VectorStoreService(settings).client.get_collections()
        dependencies["qdrant"] = "ok"
    except Exception:
        dependencies["qdrant"] = "unavailable"
    status = "ok" if all(value == "ok" for value in dependencies.values()) else "degraded"
    return HealthResponse(
        status=status,
        app_name=settings.app_name,
        timestamp=datetime.now(UTC),
        dependencies=dependencies,
    )


@router.get("/ingestion-status")
async def ingestion_status(
    user_id: str | None = Query(default=None),
    workspace_id: str | None = Query(default=None),
) -> dict[str, Any]:
    documents = await DocumentRepository().list(user_id=user_id, workspace_id=workspace_id)
    counts: dict[str, int] = {}
    for document in documents:
        counts[document["status"]] = counts.get(document["status"], 0) + 1
    return {"total": len(documents), "by_status": counts}


@router.get("/retrieval-logs", response_model=list[RetrievalLogResponse])
async def retrieval_logs(limit: int = Query(default=50, ge=1, le=200)) -> list[RetrievalLogResponse]:
    logs = await RetrievalLogRepository().list_recent(limit=limit)
    return [RetrievalLogResponse(**log) for log in logs]


@router.get("/chat-quality")
async def chat_quality() -> dict[str, list[str]]:
    return {"debugging_checklist": EvaluationService().quality_checklist()}


@router.get("/vector-store-stats")
async def vector_store_stats(settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    return VectorStoreService(settings).collection_stats()
