"""Storage layer. The API depends on the DocumentRepository protocol, not on a database."""

from typing import Protocol
from uuid import UUID

from mfg_copilot.models import Document, DocumentType


class DocumentRepository(Protocol):
    def add(self, doc: Document) -> Document: ...
    def get(self, doc_if: UUID) -> Document | None: ...
    def list(
        self, skip: int, limit: int, doc_type: DocumentType | None = None
    ) -> tuple[list[Document], int]: ...
    def delete(self, doc_id: UUID) -> bool: ...
    def ping(self) -> bool: ...


class InMemoryDocumentRepository:
    def __init__(self)-> None:
        self._docs: dict[UUID, Document] = {}

    def add(self, doc: Document) -> Document:
        self._docs[doc.id] = doc
        return doc

    def get(self, doc_id: UUID) -> Document | None:
        return self._docs.get(doc_id)      # ✅ returns None if missing

    def list(
        self, skip: int, limit: int, doc_type: DocumentType | None = None
    ) -> tuple[list[Document], int]:
        docs = sorted(self._docs.values(), key=lambda d: d.created_at, reverse=True)

        if doc_type is not None:
            docs = [d for d in docs if d.doc_type == doc_type]

        return docs[skip : skip + limit], len(docs)

    def delete(self, doc_id: UUID) -> bool:
        return self._docs.pop(doc_id, None) is not None

    def ping(self) -> bool:
        return True
