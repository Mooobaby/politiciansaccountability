# Project Status

## Overview
Local-first RAG system for City of Winkler and RM of Stanley council minutes with detailed politician accountability tracking and automated GitHub versioning.

## Current Phase
- **Ingestion:** Winkler (2011-2025) and Stanley (2020-2025) fully ingested.
- **Accountability:** 1,788 actions extracted for 2025. Leaderboard and Timeline active.
- **API:** FastAPI server running on port 8000.
- **Frontend:** Next.js 15 app running on port 3000.
- **GitHub:** Connected to `Mooobaby/politiciansaccountability`.
- **Backup:** Automated 20-minute granular backup system active via `scripts/auto_backup_granular.sh`.

## Recent Milestones
- **2026-01-21:**
    - Completed GitHub integration and initial push to `Mooobaby/politiciansaccountability`.
    - Implemented `auto_backup_granular.sh` for persistent versioning.
    - Verified live status of all web services.
