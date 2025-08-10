from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, List
from datetime import datetime

class DocumentRef(BaseModel):
    doc_id: str = Field(..., description="Unique ID for the document")
    filename: str
    storage_path: str
    content_type: Optional[str] = None
    size_bytes: Optional[int] = None
    received_at: datetime

class ExtractedField(BaseModel):
    name: str
    value: str | None
    confidence: float = 0.0
    provenance: dict | None = None

class ReceivedEvent(BaseModel):
    type: str = "docs.received"
    doc: DocumentRef

class OcrCompletedEvent(BaseModel):
    type: str = "ocr.completed"
    doc: DocumentRef
    text: str

class ExtractCompletedEvent(BaseModel):
    type: str = "extract.completed"
    doc: DocumentRef
    fields: List[ExtractedField]

class ValidationIssue(BaseModel):
    field: str
    code: str
    message: str
    severity: str = "error"

class ValidateCompletedEvent(BaseModel):
    type: str = "validate.completed"
    doc: DocumentRef
    fields: List[ExtractedField]
    issues: List[ValidationIssue] = []

class ExportCompletedEvent(BaseModel):
    type: str = "export.completed"
    doc: DocumentRef
    export_path: str
