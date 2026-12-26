"""FastAPI dependencies: shared building blocks that endpoints ask for."""

import secrets
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from mfg_copilot.config import Settings, get_settings
from mfg_copilot.repository import DocumentRepository, InMemoryDocumentRepository

SettingsDep = Annotated[Settings, Depends(get_settings)]


@lru_cache
def _memory_repo() -> InMemoryDocumentRepository:
    return InMemoryDocumentRepository()


def get_repository() -> DocumentRepository:
    return _memory_repo()


RepoDep = Annotated[DocumentRepository, Depends(get_repository)]

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    settings: SettingsDep,
    api_key: Annotated[str | None, Security(api_key_header)],
) -> None:
    expected = settings.api_key.get_secret_value()
    if api_key is None or not secrets.compare_digest(api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
