#!/bin/bash

# Winkler & Stanley RAG System Startup

echo "Starting Winkler & Stanley Agent System..."

# 1. Database Setup
echo "[1/4] Checking Database..."
source venv/bin/activate
python scripts/setup_db.py

# 2. Ingestion (Optional Check)
if [ ! -f "data/minutes.db" ] || [ $(wc -c < "data/minutes.db") -lt 1000 ]; then
    echo "[2/4] Database looks empty. Starting ingestion in background..."
    python scripts/ingest_stanley.py > ingestion_stanley.log 2>&1 &
    # python scripts/ingest_winkler.py > ingestion_winkler.log 2>&1 & # Uncomment to run PDF ingestion
else
    echo "[2/4] Database exists. Skipping auto-ingestion. Run scripts/ingest_*.py to update."
fi

# 3. Start API
echo "[3/4] Starting RAG API (Port 8000)..."
export PYTHONPATH=$PYTHONPATH:.
uvicorn apps.rag_api.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &
API_PID=$!
echo "API running with PID $API_PID"

# 4. Start Frontend

echo "[4/4] Starting Next.js Frontend (Port 3000)..."

cd apps/web

npm run dev &

FRONTEND_PID=$!



# 5. Start Automatic Granular Backup

echo "[Bonus] Starting 20-minute Granular Backup..."

cd ../..

./scripts/auto_backup_granular.sh &

BACKUP_PID=$!



echo "System Running!"

echo "-> Frontend: http://localhost:3000"

echo "-> API:      http://localhost:8000"

echo "Logs: api.log, ingestion_*.log"

echo "Press Ctrl+C to stop everything."



trap "kill $API_PID $FRONTEND_PID $BACKUP_PID; exit" INT

wait
