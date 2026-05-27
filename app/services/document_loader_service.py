from pathlib import Path

from langchain_core.documents import Document

from app.core.exceptions import AppException


class DocumentLoaderService:
    def load(self, file_path: str | Path, file_type: str) -> list[Document]:
        try:
            if file_type == "pdf":
                from langchain_community.document_loaders import PyPDFLoader

                loader = PyPDFLoader(str(file_path))
            elif file_type == "docx":
                from langchain_community.document_loaders import Docx2txtLoader

                loader = Docx2txtLoader(str(file_path))
            elif file_type in {"txt", "md"}:
                from langchain_community.document_loaders import TextLoader

                loader = TextLoader(str(file_path), encoding="utf-8")
            elif file_type == "csv":
                from langchain_community.document_loaders import CSVLoader

                loader = CSVLoader(str(file_path))
            elif file_type == "html":
                from langchain_community.document_loaders import BSHTMLLoader

                loader = BSHTMLLoader(str(file_path))
            else:
                raise AppException("Unsupported file type.", "INVALID_FILE_TYPE")
            return loader.load()
        except AppException:
            raise
        except Exception as exc:
            raise AppException(
                f"Document parsing failed: {exc}",
                "DOCUMENT_PARSING_FAILED",
                status_code=422,
            ) from exc
