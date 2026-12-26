from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class DocumentType(StrEnum):
    SOP = "sop"
    WORK_INSTRUCTION = "work_instruction"
    EQUIPMENT_MANUAL = "equipment_manual"
    MAINTENANCE_LOG = "maintenance_log"
    NCR = "ncr"
    CAPA = "capa"
    PFMEA = "pfmea"
    CONTROL_PLAN = "control_plan"
    INSPECTION_REPORT = "inspection_report"
    SHIFT_HANDOVER = "shift_handover"


class DocumentCreate(BaseModel):
    """What a client sends to create a document."""

    title: str = Field(min_length=3, max_length=200_000)
    doc_type: DocumentType
    content: str = Field(min_length=3, max_length=200_000)
    equipment_id: str | None = Field(default=None, max_length=50)
    revision: str = Field(default="A", max_length=10)


class Document(DocumentCreate):
    """A stored document: everything in DocumentCreate plus server-assigned fields."""

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class DocumentSummary(BaseModel):
    """A light version for list endpoints: no full content."""

    id: UUID
    title: str
    doc_type: DocumentType
    equipment_id: str | None
    revision: str
    created_at: datetime


class DocumentPage(BaseModel):
    items: list[DocumentSummary]
    total: int
    skip: int
    limit: int


class HealthResponse(BaseModel):
    status: str
    storage: str
    database: str
