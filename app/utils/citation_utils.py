from typing import Any

from langchain_core.documents import Document


def build_citations(docs_with_scores: list[tuple[Document, float | None]]) -> list[dict[str, Any]]:
    seen: set[tuple[Any, Any, Any]] = set()
    citations: list[dict[str, Any]] = []
    for doc, score in docs_with_scores:
        metadata = doc.metadata or {}
        key = (metadata.get("document_id"), metadata.get("page"), metadata.get("chunk_index"))
        if key in seen:
            continue
        seen.add(key)
        citations.append(
            {
                "document_id": metadata.get("document_id"),
                "filename": metadata.get("filename"),
                "page": metadata.get("page"),
                "chunk_index": metadata.get("chunk_index"),
                "source": metadata.get("source"),
                "score": score,
            }
        )
    return citations


def format_documents(docs: list[Document]) -> str:
    parts: list[str] = []
    for doc in docs:
        metadata = doc.metadata or {}
        source = metadata.get("filename") or metadata.get("source") or "unknown"
        page = metadata.get("page")
        chunk_index = metadata.get("chunk_index")
        label = f"[source={source}; page={page}; chunk={chunk_index}]"
        parts.append(f"{label}\n{doc.page_content}")
    return "\n\n".join(parts)
