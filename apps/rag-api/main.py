from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
import os

# Configuration
QDRANT_PATH = os.path.join(os.path.dirname(__file__), "../../../qdrant/storage")
COLLECTION_NAME = "winkler_minutes"
MODEL_NAME = "all-MiniLM-L6-v2"

app = FastAPI(title="Winkler & Stanley Council Minutes RAG API")

# Initialize clients (lazy loading could be better for startup, but simple for now)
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

@app.get("/")
def read_root():
    return {"message": "Winkler & Stanley RAG API is running"}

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
