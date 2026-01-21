# Winkler Municipal Accountability RAG + MCP System

## Overview
This system is a local-first, citation-grounded tool designed to provide verifiable facts from City of Winkler council meeting minutes. It avoids hallucination by enforcing strict RAG (Retrieval-Augmented Generation) protocols and using MCP (Model Context Protocol) to govern AI tool usage.

## Architecture
- **Frontend**: Next.js 15 App Router (`apps/web`)
- **Backend**: FastAPI RAG Server (`apps/rag-api`)
- **Orchestration**: MCP Server (`services/mcp-server`)
- **Storage**: Qdrant Vector DB (`qdrant/`) + Local Filesystem

## Getting Started
See `docs/BLUEPRINT.md` for strict architectural guidelines.

### Prerequisites
- Python 3.11+
- Node.js 20+
- Qdrant (Docker or Local Binary)

## Directory Structure
- `apps/`: Application source code (Web, API).
- `services/`: Microservices (MCP).
- `data/`: Raw PDF storage and processed metadata.
- `scripts/`: Ingestion and maintenance scripts.
