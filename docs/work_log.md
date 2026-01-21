# Work Log

## 2026-01-21
- **Process Persistence:**
    - Created and enabled `winkler-rag.service` using `systemctl --user`.
    - Automated startup of both API and Frontend.
- **Politician Accountability:**
    - Created `scripts/process_votes.py` to parse raw minutes for voting data.
    - Successfully extracted 1,788 vote/motion actions for the year 2025.
    - Updated `apps/rag_api/main.py` with `/stats/members` and `/stats/member/{name}` endpoints.
- **Documentation:**
    - Updated `project_status.md`, `work_log.md`, and `TODO.md`.
    - Saved persistent mandate to memory for future Turn-based automation.
- **GitHub:**
    - Initialized git and attempted repo creation; blocked by authentication requirement.