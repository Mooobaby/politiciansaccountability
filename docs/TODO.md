# TODO

## High Priority
- [ ] **Fix API Launch:** Resolve `ModuleNotFoundError` for `winkler_agent.apps.rag_api` when running uvicorn.
- [ ] **Universal Ingestion:** Implement `ingest_universal.py` or modify shared logic to handle PDF, HTML, Text, and Images (OCR) via a unified interface.
- [ ] **Verify Citations:** Ensure Stanley HTML chunks have correct metadata (Date/Title) since they lack page numbers.

## Frontend
- [ ] Initialize Next.js 15 project in `apps/web`.
- [ ] Create search UI with "Source" and "Date" filters.

## Infrastructure
- [ ] Create a consolidated `start_system.sh` script to run ingestion and API.
- [ ] Setup log rotation for the agent.