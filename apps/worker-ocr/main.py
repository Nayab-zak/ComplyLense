import asyncio, os
from pathlib import Path
from fastapi import FastAPI
from comply_shared.schemas import ReceivedEvent, OcrCompletedEvent
from comply_shared.events import Subjects
from comply_shared.nats_utils import NatsBus

app = FastAPI(title="ComplyLense Worker OCR", version="0.1.0")
bus = NatsBus()

@app.on_event("startup")
async def startup():
    await bus.connect()
    async def handle(msg: dict):
        evt = ReceivedEvent(**msg)
        # MOCK OCR: read bytes and pretend to extract text length
        p = Path(evt.doc.storage_path)
        text = f"Mock OCR text for {p.name} (bytes={p.stat().st_size})"
        out = OcrCompletedEvent(doc=evt.doc, text=text)
        await bus.publish(Subjects.OCR_DONE, out.model_dump())
    asyncio.create_task(bus.subscribe(Subjects.RECEIVED, handle))

@app.get("/health")
async def health():
    return {"status": "ok"}
