"""The FastAPI application and its routes."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status

from mfg_copilot.deps import RepoDep, SettingsDep, require_api_key
from mfg_copilot.models import (
    Document,
    DocumentCreate,
    DocumentPage,
    DocumentSummary,
    DocumentType,
    HealthResponse,
)

app = FastAPI(
    title="Manufacturing Knowledge Copilot",
    version="0.1.0",
    description="Ask questions over plant documents, with citations.",
)


@app.get("/health", tags=["ops"])
def health(settings: SettingsDep, repo: RepoDep) -> HealthResponse:
    db_ok = repo.ping()
    return HealthResponse(
        status="ok" if db_ok else "degraded",
        storage=settings.storage,
        database="up" if db_ok else "down",
    )


@app.post(
    "/documents",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
    tags=["documents"],
)
def create_document(payload: DocumentCreate, repo: RepoDep) -> Document:
    return repo.add(Document(**payload.model_dump()))


@app.get("/documents", dependencies=[Depends(require_api_key)], tags=["documents"])
def list_documents(
    repo: RepoDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    doc_type: DocumentType | None = None,
) -> DocumentPage:
    docs, total = repo.list(skip=skip, limit=limit, doc_type=doc_type)
    items = [DocumentSummary.model_validate(d.model_dump()) for d in docs]
    return DocumentPage(items=items, total=total, skip=skip, limit=limit)


@app.get("/documents/{doc_id}", dependencies=[Depends(require_api_key)], tags=["documents"])
def get_document(doc_id: UUID, repo: RepoDep) -> Document:
    doc = repo.get(doc_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@app.delete(
    "/documents/{doc_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_api_key)],
    tags=["documents"],
)
def delete_document(doc_id: UUID, repo: RepoDep) -> Response:
    if not repo.delete(doc_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
