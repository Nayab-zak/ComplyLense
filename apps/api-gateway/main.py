import os, uuid, asyncio
from fastapi.encoders import jsonable_encoder
from datetime import datetime
from fastapi import FastAPI, UploadFile, File, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from comply_shared.schemas import DocumentRef, ReceivedEvent
from comply_shared.events import Subjects
from comply_shared.nats_utils import NatsBus

API_KEY = os.getenv("API_KEY", "dev-key-change-in-prod")
STORAGE_PATH = Path(os.getenv("STORAGE_PATH", "/data/storage"))
STORAGE_PATH.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="ComplyLense API Gateway", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

bus = NatsBus()

@app.on_event("startup")
async def startup():
    await bus.connect()
    # Ensure JetStream stream exists for docs.received
    await bus.create_stream("RECEIVED", ["docs.received"])

@app.get("/health")
async def health():
    return {"status": "ok"}

class UploadResponse(BaseModel):
    doc_id: str

@app.post("/v1/docs", response_model=UploadResponse)
async def upload(file: UploadFile = File(...), x_api_key: str = Header(None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # Save file
    doc_id = str(uuid.uuid4())
    dest = STORAGE_PATH / f"{doc_id}__{file.filename}"
    content = await file.read()
    with open(dest, "wb") as f:
        f.write(content)
    doc = DocumentRef(
        doc_id=doc_id,
        filename=file.filename,
        storage_path=str(dest),
        content_type=file.content_type,
        size_bytes=len(content),
        received_at=datetime.utcnow(),
    )
    evt = ReceivedEvent(doc=doc)
    await bus.publish(Subjects.RECEIVED, jsonable_encoder(evt))
    return UploadResponse(doc_id=doc_id)
