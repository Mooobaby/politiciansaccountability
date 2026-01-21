# Work Log

## 2026-01-20
- **Stanley Ingestion:**
    - Discovered Stanley minutes are hosted on `stanley.allnetmeetings.com` in HTML format.
    - Wrote `scripts/debug_stanley_page.py` to analyze page structure.
    - Rewrote `scripts/ingest_stanley.py` to:
        - Paginate through the AllNetMeetings grid.
        - Scrape meeting dates and titles.
        - Extract raw HTML/text content from meeting pages.
        - Save local HTML copies for provenance.
        - Ingest text directly into Qdrant using `process_text`.
- **Shared Utilities:**
    - Updated `scripts/ingest_shared.py` to include `process_text` for non-PDF sources.
- **RAG API:**
    - Created `apps/rag-api/main.py` using FastAPI and Qdrant.
    - Attempted to run API but encountered `ModuleNotFoundError`.
- **Documentation:**
    - Created `apps/web/README.md`.
    - Updated project status and work log.