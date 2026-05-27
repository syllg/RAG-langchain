class EvaluationService:
    def quality_checklist(self) -> list[str]:
        return [
            "Check document indexed status and user/workspace filters.",
            "Inspect parsing quality for empty pages, tables, and scanned PDFs.",
            "Review chunk size, overlap, headings, page, and source metadata.",
            "Verify embedding model consistency and Qdrant vector dimensions.",
            "Inspect top-k relevance, score threshold, MMR, or reranking needs.",
            "Confirm prompt requires grounded answers and no-answer fallback.",
            "Review LLM output for unsupported claims and missing citations.",
        ]
