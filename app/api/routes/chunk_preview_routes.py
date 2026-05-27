from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException
from app.core.security import require_api_key
from app.services.document_loader_service import DocumentLoaderService
from app.services.text_splitter_service import TextSplitterService
from app.utils.file_utils import get_file_type, validate_upload_metadata

router = APIRouter(prefix="/chunk-preview", tags=["chunk-preview"], dependencies=[Depends(require_api_key)])


@router.post("")
async def chunk_preview(
    file: UploadFile = File(...),
    chunk_size: int = Form(default=1000, ge=100, le=8000),
    chunk_overlap: int = Form(default=150, ge=0, le=2000),
    settings: Settings = Depends(get_settings),
) -> dict:
    file_type = validate_upload_metadata(file, settings)
    content = await file.read()
    if not content:
        raise AppException("Uploaded file is empty.", "EMPTY_FILE")

    with NamedTemporaryFile(delete=False, suffix=f".{file_type}") as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        docs = DocumentLoaderService().load(tmp_path, file_type)
        splitter = TextSplitterService(settings=settings, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        chunks = splitter.split(
            docs,
            document_id="preview",
            user_id="preview_user",
            workspace_id=None,
            filename=file.filename or "preview",
        )

        return {
            "filename": file.filename,
            "file_type": file_type,
            "file_size": len(content),
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
            "total_chunks": len(chunks),
            "chunks": [
                {
                    "chunk_index": i,
                    "page": chunk.metadata.get("page"),
                    "text": chunk.page_content,
                    "char_count": len(chunk.page_content),
                }
                for i, chunk in enumerate(chunks)
            ],
        }
    finally:
        Path(tmp_path).unlink(missing_ok=True)
