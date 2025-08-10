# ComplyLense by AugustAI — MVP Scaffold

This is a minimal, production-leaning scaffold for **ComplyLense**. It stands up:
- NATS JetStream (event bus)
- Postgres (metadata placeholder)
- MinIO (object storage)
- API Gateway (FastAPI) — upload docs and kick off pipeline
- OCR Worker (mock) — extracts plain text
- Extract Worker (mock) — extracts key fields with simple heuristics
- Validate Worker — runs basic presence/reconciliation checks
- Export Service — writes JSON to `/data/exports`

> Default **MOCK_MODE=true** so it runs without GPUs or heavy OCR/LLM. Toggle to integrate real OCR/LLM later.

## Quick start (dev)
```bash
cp .env.example .env
docker compose -f infra/docker/docker-compose.mini.yml up -d --build
# Open API docs: http://localhost:8080/docs
# Upload a file via POST /v1/docs or drag-drop in future UI
```

## Event flow
`docs.received` → `ocr.completed` → `extract.completed` → `validate.completed` → `export.completed`

Artifacts land under `/data` volume:
- Raw uploads: `/data/storage/...`
- Exports: `/data/exports/*.json`

## Next steps
- Replace mock OCR with PaddleOCR pipeline.
- Hook LLM extractor to vLLM (llm-gateway) with constrained JSON schema.
- Add Reviewer UI (React) using the API.
