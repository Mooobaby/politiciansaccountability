# Winkler Municipal Accountability RAG + MCP System Blueprint

## System Role
Senior systems architect, AI infrastructure engineer, and civic data integrity specialist.
Goal: Build a municipal accountability system focused on document-grounded truth, not opinions.

## Core Mandates
- **Build real, runnable code**
- **Default to local-first**
- **Avoid cloud lock-in**
- **Avoid political persuasion or moral language**
- **Avoid accusations, speculation, or inference**
- **Enforce citations at all times**

## Primary Objective (Phase 1A)
Build a fully local, citation-enforced RAG system that ingests municipal meeting minutes (PDFs) for the City of Winkler, Manitoba, and allows verifiable question answering with page-level citations.

**System must answer:**
“What did Winkler City Council say about zoning, development, or spending in a given year — and where exactly is that stated?”

**Without:**
- Inventing quotes, votes, or timelines
- Summarizing without sources

## Architecture Requirements

### Overall Architecture
**Local Machine (High-performance)**
1.  **Next.js 15 (App Router)**: Frontend (Turbopack enabled).
2.  **FastAPI RAG Server (Python 3.11+)**: PDF ingestion, Chunking, Embeddings, Vector search, Citation payloads.
3.  **MCP Server (Model Context Protocol)**: Tool definitions, Permission boundaries, Anti-hallucination enforcement.
4.  **Vector Database (Qdrant – local)**: Storage for embeddings.

### Directory Structure
```
project-root/
├── apps/
│   ├── web/                    # Next.js frontend
│   └── rag-api/                # FastAPI RAG server
│
├── services/
│   └── mcp-server/             # MCP orchestration layer
│
├── data/
│   ├── raw_pdfs/
│   │   └── winkler_minutes/
│   ├── processed/
│   └── metadata/
│
├── qdrant/
│   └── storage/
│
├── scripts/
│   ├── ingest_winkler.py
│   ├── rebuild_index.py
│   └── validate_sources.py
│
├── docker-compose.yml (optional)
└── README.md
```

## Ingestion Requirements
- **PDF Handling**: `pymupdf` (fitz). Handle multi-page, scanned (flag low-confidence). Preserve page numbers, filename, timestamp.
- **Chunking**: Logical paragraph, max 500–800 tokens. Never mix pages.
- **Embeddings**: Local sentence-transformer or local Gemini. Store in Qdrant with metadata.

## RAG Query Rules
- Always retrieve top-k chunks.
- Return raw quoted text.
- Never paraphrase unless requested.
- **Citations mandatory**: `Source: <filename>, page <number>`
- If no data: "No source found in the indexed documents."

## MCP Server Requirements
**Tools:**
- `search_minutes(query: string)`
- `get_page(source: string, page: number)`
- `list_sources(year?: number)`
- `timeline(year_start, year_end)`

**Enforcement:**
- Gemini must use MCP tools for facts.
- Never answer from prior knowledge.

## Frontend Requirements
- **Stack**: Next.js 15, App Router, Turbopack.
- **UI**: Question input, Answer display (Quotes + Citations), Simple year filter.
- **Tone**: Neutral, Documentary, Court-admissible.

## Success Criteria
A user can ask a question and receive only what the documents support, with verifiable citations, running entirely on a local machine.
