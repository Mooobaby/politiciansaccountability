from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from sentence_transformers import SentenceTransformer
import os
import sqlite3
from .analysis import analyze_meeting_html

# Configuration
# Path relative to apps/rag_api/main.py
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
QDRANT_PATH = os.path.join(ROOT_DIR, "winkler_agent/qdrant/storage")
DB_PATH = os.path.join(ROOT_DIR, "winkler_agent/data/minutes.db")
RAW_FILES_PATH = os.path.join(ROOT_DIR, "winkler_agent/data/raw_pdfs")
COLLECTION_NAME = "winkler_minutes"
MODEL_NAME = "all-MiniLM-L6-v2"

app = FastAPI(title="Winkler & Stanley Council Minutes RAG API")

# Mount raw files
os.makedirs(RAW_FILES_PATH, exist_ok=True)
app.mount("/files", StaticFiles(directory=RAW_FILES_PATH), name="files")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
try:
    client = QdrantClient(path=QDRANT_PATH)
    model = SentenceTransformer(MODEL_NAME)
except Exception as e:
    print(f"Error initializing Qdrant or Model: {e}")
    client = None
    model = None

class SearchRequest(BaseModel):
    query: str
    limit: int = 5

class ChatRequest(BaseModel):
    query: str
    meeting_id: str

class SearchResult(BaseModel):
    text: str
    source: str
    page: int
    year: int
    score: float

class Meeting(BaseModel):
    id: str
    source: str
    title: str
    date: Optional[str]
    filename: str
    # text_content: excluded from list view for performance

@app.get("/")
def read_root():
    return {"message": "Winkler & Stanley RAG API is running"}

@app.get("/meetings", response_model=List[Meeting])
def list_meetings(
    source: Optional[str] = None, 
    search: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    query = "SELECT id, source, title, date, filename FROM meetings WHERE 1=1"
    params = []
    
    if source:
        query += " AND source = ?"
        params.append(source)
        
    if search:
        # Hybrid: Keyword search using FTS if available, or LIKE
        # Using FTS table for speed
        # Check if FTS matches any id
        fts_query = """
            AND id IN (
                SELECT meeting_id FROM search_index WHERE search_index MATCH ? 
            )
        """
        # FTS syntax in sqlite: "keyword" or "keyword*"
        # We need to sanitize a bit.
        safe_search = f'"{search}"'
        try:
            # Try simple FTS
            c.execute(f"SELECT meeting_id FROM search_index WHERE search_index MATCH ?", (safe_search,))
            # If no error, append logic.
            # actually we can just join.
            query = """
                SELECT m.id, m.source, m.title, m.date, m.filename 
                FROM meetings m
                JOIN search_index s ON m.id = s.meeting_id
                WHERE search_index MATCH ?
            """
            params = [safe_search] # replace params entirely for FTS path
            if source:
                query += " AND m.source = ?"
                params.append(source)
        except:
            # Fallback to LIKE if FTS syntax fails
            query += " AND (title LIKE ? OR text_content LIKE ?)"
            params.append(f"%{search}%")
            params.append(f"%{search}%")
            
    query += " ORDER BY date DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    return [
        Meeting(
            id=row['id'],
            source=row['source'],
            title=row['title'],
            date=row['date'],
            filename=row['filename']
        ) for row in rows
    ]

@app.get("/meetings/{id}")
def get_meeting(id: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM meetings WHERE id = ?", (id,))
    row = c.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    return dict(row)

@app.get("/meetings/{id}/analysis")
def analyze_meeting(id: str):
    # Fetch file path/content
    meeting = get_meeting(id)
    filename = meeting['filename']
    source = meeting['source']
    
    # Locate file
    # Try source folder first
    possible_paths = [
        os.path.join(RAW_FILES_PATH, f"{source}_minutes", filename),
        os.path.join(RAW_FILES_PATH, "winkler_minutes", filename),
        os.path.join(RAW_FILES_PATH, "stanley_minutes", filename),
        os.path.join(RAW_FILES_PATH, filename)
    ]
    
    path = None
    for p in possible_paths:
        if os.path.exists(p):
            path = p
            break
            
    if not path:
        # Fallback to DB text if file missing (less accurate for layout)
        return analyze_meeting_html(meeting['full_text'])
        
    # Read file
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return analyze_meeting_html(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
def chat_with_meeting(request: ChatRequest):
    """
    Retrieves context for a specific meeting.
    In a full system, this would call OpenAI/Gemini. 
    Here, we return the RAG context for the frontend to display.
    """
    if not client or not model:
        raise HTTPException(status_code=500, detail="Search service not initialized")

    # Fetch meeting filename to filter by source
    meeting = get_meeting(request.meeting_id)
    filename = meeting['filename']

    vector = model.encode(request.query).tolist()
    
    # Filter by source filename
    results_obj = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vector,
        limit=5,
        query_filter=qmodels.Filter(
            must=[
                qmodels.FieldCondition(
                    key="source",
                    match=qmodels.MatchValue(value=filename)
                )
            ]
        )
    )
    
    results = results_obj.points
    
    return {
        "answer": "Context found:",
        "context": [h.payload.get("text") for h in results]
    }

@app.get("/stats/members")
def get_member_stats():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    # Join people and actions
    c.execute('''
        SELECT p.name as person_name, count(a.id) as total_actions,
        SUM(CASE WHEN a.action_type="MOVED" THEN 1 ELSE 0 END) as moved,
        SUM(CASE WHEN a.action_type="SECONDED" THEN 1 ELSE 0 END) as seconded
        FROM people p
        LEFT JOIN actions a ON p.id = a.person_id
        GROUP BY p.id
        ORDER BY total_actions DESC
    ''')
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.get("/stats/member/{name}")
def get_member_timeline(name: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    # Resolve name to ID first? Or join on name.
    # New schema uses people.name.
    c.execute('''
        SELECT a.action_type as vote_type, ai.content as topic, m.date, m.title, m.id as meeting_id
        FROM people p
        JOIN actions a ON p.id = a.person_id
        JOIN meetings m ON a.meeting_id = m.id
        LEFT JOIN agenda_items ai ON a.item_id = ai.id
        WHERE p.name = ?
        ORDER BY m.date DESC
    ''', (name,))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]

@app.post("/search", response_model=List[SearchResult])
def search(request: SearchRequest):
    if not client or not model:
        raise HTTPException(status_code=500, detail="Search service not initialized")

    try:
        # Generate embedding
        vector = model.encode(request.query).tolist()

        # Search Qdrant
        # client.search seems missing in this environment, using query_points
        results_obj = client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            limit=request.limit
        )
        results = results_obj.points

        response = []
        for hit in results:
            payload = hit.payload
            response.append(SearchResult(
                text=payload.get("text", ""),
                source=payload.get("source", "unknown"),
                page=payload.get("page", 0),
                year=payload.get("year", 0),
                score=hit.score
            ))
        
        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
