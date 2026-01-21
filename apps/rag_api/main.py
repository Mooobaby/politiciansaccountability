from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
import os
import sqlite3

# Configuration
QDRANT_PATH = os.path.join(os.path.dirname(__file__), "../../../qdrant/storage")
DB_PATH = os.path.join(os.path.dirname(__file__), "../../../data/minutes.db")
COLLECTION_NAME = "winkler_minutes"
MODEL_NAME = "all-MiniLM-L6-v2"

app = FastAPI(title="Winkler & Stanley Council Minutes RAG API")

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

@app.post("/search", response_model=List[SearchResult])
def search(request: SearchRequest):
    if not client or not model:
        raise HTTPException(status_code=500, detail="Search service not initialized")

    try:
        # Generate embedding
        vector = model.encode(request.query).tolist()

        # Search Qdrant
        results = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=vector,
            limit=request.limit
        )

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
