# Winkler & Stanley Council Minute RAG

A local-first RAG application for searching and citing council meeting minutes.

## Components

- **Frontend:** Next.js 15 (pending)
- **API:** FastAPI + Qdrant
- **Ingestion:**
  - `ingest_winkler.py`: Scrapes City of Winkler site, downloads PDFs, chunks, and embeds.
  - `ingest_stanley.py`: Scrapes RM of Stanley AllNetMeetings portal, extracts HTML text directly, chunks, and embeds.
- **Storage:** Qdrant (local SQLite/disk)

## Setup

1.  **Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Ingestion:**
    ```bash
    python winkler_agent/scripts/ingest_winkler.py
    python winkler_agent/scripts/ingest_stanley.py
    ```
3.  **Run API:**
    ```bash
    uvicorn winkler_agent.apps.rag_api.main:app --reload
    ```

## Notes

- Stanley minutes are ingested as raw HTML text, preserved in `data/raw_pdfs/stanley_minutes` with `.html` extension.
- Winkler minutes are PDFs.
