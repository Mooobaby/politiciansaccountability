# Project Status

## Overview
Local-first RAG system for City of Winkler and RM of Stanley council minutes with detailed politician accountability tracking.

## Current Phase
- **Ingestion:** 
    - **Winkler:** COMPLETE. 2011-2025 data ingested.
    - **Stanley:** COMPLETE. 2020-2025 data ingested.
- **Accountability Tracking:**
    - **Votes Table:** Populated with 1,788 actions for 2025.
    - **Extraction:** Automated detection of Movers, Seconders, and Recorded Votes.
- **API:** 
    - **Endpoints:** `/meetings`, `/search`, `/stats/members`, `/stats/member/{name}`.
    - **Status:** Running as a `systemd` user service.
- **Frontend:** 
    - **Status:** Next.js 15 app running on port 3000.
    - **URL:** [http://localhost:3000](http://localhost:3000)

## Recent Milestones
- **2026-01-21:** 
    - Implemented `systemd` user service (`winkler-rag.service`) for permanent background persistence.
    - Added politician accountability backend (SQL extraction of votes).
    - Integrated statistics endpoints into the FastAPI server.

## Known Issues
- GitHub automation pending user authentication (`gh auth login`).