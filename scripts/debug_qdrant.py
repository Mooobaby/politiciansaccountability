import os
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

# Replicate API Path Logic
# ../apps/rag_api/main.py vs ../scripts/debug_qdrant.py
# Scripts is one level deeper than root, Rag API is two levels. 
# But let's verify the PHYSICAL path.

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # winkler_agent/scripts
ROOT_DIR = os.path.dirname(BASE_DIR) # winkler_agent
QDRANT_PATH = os.path.join(ROOT_DIR, "qdrant", "storage")

print(f"Debug Script: Checking Qdrant at: {QDRANT_PATH}")

if not os.path.exists(QDRANT_PATH):
    print("ERROR: Path does not exist!")
else:
    print("Path exists.")

client = QdrantClient(path=QDRANT_PATH)

print("Collections:")
try:
    collections = client.get_collections()
    for c in collections.collections:
        print(f" - {c.name}")
        
    if "winkler_minutes" in [c.name for c in collections.collections]:
        info = client.get_collection("winkler_minutes")
        print(f"Collection 'winkler_minutes' found. Points count: {info.points_count}")
        
        # Search Test
        model = SentenceTransformer("all-MiniLM-L6-v2")
        vector = model.encode("road").tolist()
        
        # Try query_points
        print("Testing query_points...")
        results_obj = client.query_points(
            collection_name="winkler_minutes", 
            query=vector, 
            limit=3
        )
        results = results_obj.points
        
        print(f"Search for 'road' found {len(results)} results.")
        for r in results:
            print(f" - Score: {r.score}, Source: {r.payload.get('source')}")
    else:
        print("ERROR: Collection 'winkler_minutes' NOT FOUND.")

except Exception as e:
    print(f"Error inspecting Qdrant: {e}")
