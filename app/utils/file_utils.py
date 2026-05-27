import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import Settings
from app.core.exceptions import AppException

SUPPORTED_FILE_TYPES = {"pdf", "docx", "txt", "md", "markdown", "csv", "html", "htm"}


def get_file_type(filename: str) -> str:
    suffix = Path(filename).suffix.lower().lstrip(".")
    if suffix == "markdown":
        return "md"
    if suffix == "htm":
        return "html"
    return suffix


def validate_upload_metadata(file: UploadFile, settings: Settings) -> str:
    file_type = get_file_type(file.filename or "")
    if file_type not in SUPPORTED_FILE_TYPES:
        raise AppException("Unsupported file type.", "INVALID_FILE_TYPE")
    if not file.filename:
        raise AppException("Invalid filename.", "DOCUMENT_VALIDATION_FAILED")
    return file_type


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def build_storage_path(upload_dir: Path, original_filename: str) -> Path:
    extension = Path(original_filename).suffix.lower()
    return upload_dir / f"{uuid4().hex}{extension}"


async def read_upload_file(file: UploadFile, max_size_bytes: int) -> bytes:
    content = await file.read()
    if not content:
        raise AppException("Uploaded file is empty.", "EMPTY_FILE")
    if len(content) > max_size_bytes:
        raise AppException("Uploaded file exceeds size limit.", "FILE_TOO_LARGE", status_code=413)
    return content
