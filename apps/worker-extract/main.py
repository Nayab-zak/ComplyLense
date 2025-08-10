import asyncio, re
from fastapi import FastAPI
from comply_shared.schemas import OcrCompletedEvent, ExtractCompletedEvent, ExtractedField
from comply_shared.events import Subjects
from comply_shared.nats_utils import NatsBus

app = FastAPI(title="ComplyLense Worker Extract", version="0.1.1")
bus = NatsBus()

def infer_doc_type(text: str) -> tuple[str, float]:
    t = text.lower()
    if any(k in t for k in ["bill of lading", "bill_of_lading", "b/l", "bol"]):
        return "bill_of_lading", 0.95
    if "certificate of origin" in t or "coo" in t:
        return "certificate_of_origin", 0.95
    if "invoice" in t:
        return "commercial_invoice", 0.95
    return "unknown", 0.2

@app.on_event("startup")
async def startup():
    await bus.connect()
    async def handle(msg: dict):
        evt = OcrCompletedEvent(**msg)
        dtype, conf = infer_doc_type(evt.text)
        fields = [
            ExtractedField(name="document_type", value=dtype, confidence=conf),
            ExtractedField(name="ref_id", value=re.sub(r'[^0-9A-Za-z]', '', evt.doc.doc_id)[:10], confidence=0.9),
        ]
        out = ExtractCompletedEvent(doc=evt.doc, fields=fields)
        await bus.publish(Subjects.EXTRACT_DONE, out.model_dump())
    asyncio.create_task(bus.subscribe(Subjects.OCR_DONE, handle))

@app.get("/health")
async def health():
    return {"status": "ok"}
