from langchain_core.documents import Document

from app.utils.citation_utils import build_citations, format_documents


def test_build_citations_deduplicates_sources():
    doc = Document(
        page_content="Refund is available.",
        metadata={"document_id": "doc_1", "filename": "policy.pdf", "page": 3, "chunk_index": 7},
    )
    citations = build_citations([(doc, 0.82), (doc, 0.82)])
    assert len(citations) == 1
    assert citations[0]["document_id"] == "doc_1"
    assert citations[0]["page"] == 3


def test_format_documents_includes_source_metadata():
    doc = Document(
        page_content="Refund is available.",
        metadata={"filename": "policy.pdf", "page": 3, "chunk_index": 7},
    )
    formatted = format_documents([doc])
    assert "policy.pdf" in formatted
    assert "Refund is available." in formatted
