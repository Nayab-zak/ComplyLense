import os, json, asyncio
from pathlib import Path
from fastapi import FastAPI
from comply_shared.schemas import ValidateCompletedEvent, ExportCompletedEvent
from comply_shared.events import Subjects
from comply_shared.nats_utils import NatsBus

EXPORT_PATH = Path(os.getenv("EXPORT_PATH", "/data/exports"))
EXPORT_PATH.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="ComplyLense Export Service", version="0.1.0")
bus = NatsBus()

@app.on_event("startup")
async def startup():
    await bus.connect()
    async def handle(msg: dict):
        evt = ValidateCompletedEvent(**msg)
        out_path = EXPORT_PATH / f"{evt.doc.doc_id}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(evt.model_dump(), f, indent=2, default=str)
        out = ExportCompletedEvent(doc=evt.doc, export_path=str(out_path))
        await bus.publish(Subjects.EXPORT_DONE, out.model_dump())
    asyncio.create_task(bus.subscribe(Subjects.VALIDATE_DONE, handle))

@app.get("/health")
async def health():
    return {"status": "ok"}
