import asyncio
from fastapi import FastAPI
from comply_shared.schemas import ExtractCompletedEvent, ValidateCompletedEvent, ValidationIssue
from comply_shared.events import Subjects
from comply_shared.nats_utils import NatsBus

app = FastAPI(title="ComplyLense Worker Validate", version="0.1.0")
bus = NatsBus()

@app.on_event("startup")
async def startup():
    await bus.connect()
    async def handle(msg: dict):
        evt = ExtractCompletedEvent(**msg)
        issues = []
        # minimal rule: document_type must not be unknown
        dtype = next((f.value for f in evt.fields if f.name == "document_type"), None)
        if dtype in (None, "unknown"):
            issues.append(ValidationIssue(field="document_type", code="REQ", message="Document type could not be determined."))
        out = ValidateCompletedEvent(doc=evt.doc, fields=evt.fields, issues=issues)
        await bus.publish(Subjects.VALIDATE_DONE, out.model_dump())
    asyncio.create_task(bus.subscribe(Subjects.EXTRACT_DONE, handle))

@app.get("/health")
async def health():
    return {"status": "ok"}
