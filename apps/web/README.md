# Winkler & Stanley Council Minute RAG

A local-first RAG application for searching and citing council meeting minutes.

## Components

- **Frontend:** Next.js 15 (App Router, Tailwind CSS)
- **API:** FastAPI + Qdrant + SQLite
- **Ingestion:**
  - `ingest_winkler.py`: Scrapes City of Winkler site (PDFs).
  - `ingest_stanley.py`: Scrapes RM of Stanley AllNetMeetings (HTML).
  - `ingest_universal.py`: Recursively ingests PDF, HTML, Text, and Images.
- **Storage:** 
  - Qdrant (Vectors)
  - SQLite (Metadata + Full Text Search)

## Data Coverage

- **City of Winkler:** Minutes available from **January 11, 2011** to present. Earlier records are physical (Winkler Heritage Archives).
- **RM of Stanley:** Online minutes available from **October 8, 2020** to present. Earlier records require contacting administration.

## Setup & Run

The easiest way to run the full stack:

```bash
cd winkler_agent
./setup_and_run.sh
```

This will:
1.  Initialize the SQLite database.
2.  Ingest data if missing.
3.  Start the RAG API on port 8000.
4.  Start the Next.js Frontend on port 3000.

Access the app at [http://localhost:3000](http://localhost:3000).