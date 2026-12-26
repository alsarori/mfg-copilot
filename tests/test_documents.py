from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


def test_create_requires_api_key(client: TestClient, sample_doc: dict[str, str]) -> None:
    response = client.post("/documents", json=sample_doc)
    assert response.status_code == 401


def test_wrong_api_key_is_rejected(client: TestClient, sample_doc: dict[str, str]) -> None:
    response = client.post("/documents", json=sample_doc, headers={"X-API-Key": "nope"})
    assert response.status_code == 401


def test_create_and_get_document(
    client: TestClient, auth: dict[str, str], sample_doc: dict[str, str]
) -> None:
    created = client.post("/documents", json=sample_doc, headers=auth)
    assert created.status_code == 201
    body = created.json()
    assert body["title"] == sample_doc["title"]
    assert body["revision"] == "A"  # default applied
    assert "id" in body and "created_at" in body

    fetched = client.get(f"/documents/{body['id']}", headers=auth)
    assert fetched.status_code == 200
    assert fetched.json() == body


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "ab"),  # too short
        ("doc_type", "recipe"),  # not an allowed type
        ("content", ""),  # empty
    ],
)
def test_invalid_document_returns_422(
    client: TestClient,
    auth: dict[str, str],
    sample_doc: dict[str, str],
    field: str,
    value: str,
) -> None:
    bad = {**sample_doc, field: value}
    response = client.post("/documents", json=bad, headers=auth)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_get_unknown_document_returns_404(client: TestClient, auth: dict[str, str]) -> None:
    response = client.get(f"/documents/{uuid4()}", headers=auth)
    assert response.status_code == 404


def test_list_paginates_and_filters(
    client: TestClient, auth: dict[str, str], sample_doc: dict[str, str]
) -> None:
    for i in range(5):
        client.post("/documents", json={**sample_doc, "title": f"SOP {i}"}, headers=auth)
    client.post(
        "/documents", json={**sample_doc, "title": "NCR 1", "doc_type": "ncr"}, headers=auth
    )

    page = client.get("/documents?skip=0&limit=2", headers=auth).json()
    assert page["total"] == 6
    assert len(page["items"]) == 2
    assert "content" not in page["items"][0]  # summaries only

    ncrs = client.get("/documents?doc_type=ncr", headers=auth).json()
    assert ncrs["total"] == 1
    assert ncrs["items"][0]["title"] == "NCR 1"


def test_limit_above_100_is_rejected(client: TestClient, auth: dict[str, str]) -> None:
    response = client.get("/documents?limit=101", headers=auth)
    assert response.status_code == 422


def test_delete_document(
    client: TestClient, auth: dict[str, str], sample_doc: dict[str, str]
) -> None:
    doc_id = client.post("/documents", json=sample_doc, headers=auth).json()["id"]
    assert client.delete(f"/documents/{doc_id}", headers=auth).status_code == 204
    assert client.get(f"/documents/{doc_id}", headers=auth).status_code == 404
    assert client.delete(f"/documents/{doc_id}", headers=auth).status_code == 404
