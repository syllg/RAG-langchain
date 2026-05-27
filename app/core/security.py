from fastapi import Depends, Header

from app.core.config import Settings, get_settings
from app.core.exceptions import AppException


async def require_api_key(
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    if settings.api_key and x_api_key != settings.api_key:
        raise AppException("Unauthorized access.", "UNAUTHORIZED_ACCESS", status_code=401)
