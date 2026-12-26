"""Shared pytest fixtures. pytest finds this file automatically."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from mfg_copilot.config import Settings, get_settings
from mfg_copilot.deps import get_repository
from mfg_copilot.main import app
from mfg_copilot.repository import InMemoryDocumentRepository

TEST_KEY = "test-key"


@pytest.fixture
def repo() -> InMemoryDocumentRepository:
    return InMemoryDocumentRepository()


@pytest.fixture
def client(repo: InMemoryDocumentRepository) -> Iterator[TestClient]:
    app.dependency_overrides[get_settings] = lambda: Settings(
        api_key=SecretStr(TEST_KEY), storage="memory"
    )
    app.dependency_overrides[get_repository] = lambda: repo
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def auth() -> dict[str, str]:
    return {"X-API-Key": TEST_KEY}


@pytest.fixture
def sample_doc() -> dict[str, str]:
    return {
        "title": "SOP-014 Hydrostatic shell test for gate valves",
        "doc_type": "sop",
        "content": "1. Fill the valve body with water. 2. Pressurize to 1.5x rated pressure...",
        "equipment_id": "HT-02",
    }
