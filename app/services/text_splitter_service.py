from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.utils.text_utils import clean_text


class TextSplitterService:
    def __init__(self, settings: Settings | None = None, chunk_size: int | None = None, chunk_overlap: int | None = None):
        self.settings = settings or get_settings()
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size if chunk_size is not None else self.settings.chunk_size,
            chunk_overlap=chunk_overlap if chunk_overlap is not None else self.settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def split(
        self,
        documents: list[Document],
        *,
        document_id: str,
        user_id: str,
        workspace_id: str | None,
        filename: str,
    ) -> list[Document]:
        try:
            cleaned_documents = []
            for doc in documents:
                content = clean_text(doc.page_content)
                if not content:
                    continue
                metadata = dict(doc.metadata or {})
                metadata["source"] = metadata.get("source") or filename
                cleaned_documents.append(Document(page_content=content, metadata=metadata))

            chunks = self.splitter.split_documents(cleaned_documents)
            validated: list[Document] = []
            for index, chunk in enumerate(chunks):
                content = clean_text(chunk.page_content)
                if len(content) < 20:
                    continue
                chunk.page_content = content
                chunk.metadata.update(
                    {
                        "document_id": document_id,
                        "user_id": user_id,
                        "workspace_id": workspace_id,
                        "filename": filename,
                        "chunk_index": index,
                        "source": chunk.metadata.get("source") or filename,
                    }
                )
                validated.append(chunk)

            if not validated:
                raise AppException("No valid chunks generated.", "TEXT_SPLITTING_FAILED", status_code=422)
            return validated
        except AppException:
            raise
        except Exception as exc:
            raise AppException(f"Text splitting failed: {exc}", "TEXT_SPLITTING_FAILED", status_code=422) from exc
