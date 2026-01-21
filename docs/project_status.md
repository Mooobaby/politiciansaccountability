# Project Status

## Overview
Building a local-first RAG system for City of Winkler and RM of Stanley council minutes.

## Current Phase
- **Ingestion:** 
    - Winkler: PDF ingestion operational (76 files processed).
    - Stanley: HTML text ingestion operational (126 meetings processed).
    - Universal Ingestion: Planned (PDF, HTML, Text, Image support).
- **API:** 
    - Basic FastAPI structure created (`apps/rag-api/main.py`).
    - Currently debugging module import issues during startup.
- **Frontend:** 
    - Next.js scaffolding pending.

## Recent Milestones
- **2026-01-20:** 
    - Successfully reverse-engineered RM of Stanley "AllNetMeetings" portal.
    - Implemented `ingest_stanley.py` using Playwright to scrape HTML directly, bypassing PDF requirement.
    - Implemented `process_text` in shared utility to handle raw text embedding.
    - Created initial `apps/rag-api/main.py`.

## Known Issues
- `ModuleNotFoundError` when running the RAG API via `uvicorn`. Needs `PYTHONPATH` adjustment or package restructuring.
- Universal ingestion (OCR/Images) requested but not yet implemented.