from datetime import datetime
from typing import Any

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app_name: str
    timestamp: datetime
    dependencies: dict[str, str]


class RetrievalLogResponse(BaseModel):
    query: str
    rewritten_query: str | None = None
    retrieved_chunks: list[dict[str, Any]]
    selected_context_count: int
    llm_model: str
    latency_ms: int
    created_at: datetime
