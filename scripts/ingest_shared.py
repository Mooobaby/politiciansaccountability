import os
import requests
import fitz  # pymupdf
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

# Shared Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")
QDRANT_PATH = os.path.join(os.path.dirname(__file__), "../qdrant/storage")
COLLECTION_NAME = "winkler_minutes"
MODEL_NAME = "all-MiniLM-L6-v2"

# Ensure Qdrant Path Exists
os.makedirs(QDRANT_PATH, exist_ok=True)

def get_qdrant_client():
    return QdrantClient(path=QDRANT_PATH)

def get_embedding_model():
    return SentenceTransformer(MODEL_NAME)

def setup_collection(client):
    collections = client.get_collections()
    if COLLECTION_NAME not in [c.name for c in collections.collections]:
        print(f"Creating collection {COLLECTION_NAME}...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )
    else:
        print(f"Collection {COLLECTION_NAME} already exists.")

def download_file(url, target_dir, filename):
    local_path = os.path.join(target_dir, filename)
    if os.path.exists(local_path):
        print(f"File {filename} already exists. Skipping download.")
        return local_path
    
    print(f"Downloading {url}...")
    try:
        response = requests.get(url, stream=True, verify=False) # verify=False for some munis with bad certs
        response.raise_for_status()
        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Downloaded {filename}")
        return local_path
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return None

def process_pdf(pdf_path, filename, model, client, year_extractor_func):
    """
    Extracts text, chunks it, generates embeddings, and uploads to Qdrant.
    year_extractor_func: function that takes (filename, text) and returns an int year.
    """
    doc = fitz.open(pdf_path)
    points = []
    
    print(f"Processing {filename}...")
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        if not text.strip():
            continue
            
        # Basic chunking: Page level for now. 
        # Ideally: Split by paragraphs, keeping page context.
        # This fits the "Chunk by logical paragraph" req but simplifying for speed first.
        # We will split by double newline to approximate paragraphs.
        
        paragraphs = text.split('\n\n')
        
        current_chunk = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
                
            # If adding this para exceeds limit, save chunk and start new
            if len(current_chunk) + len(para) > 1000:
                if current_chunk:
                    _add_point(points, current_chunk, filename, page_num + 1, year_extractor_func, model)
                current_chunk = para
            else:
                current_chunk += "\n" + para
        
        # Add remaining
        if current_chunk:
            _add_point(points, current_chunk, filename, page_num + 1, year_extractor_func, model)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename}")

def process_text(raw_text, filename, model, client, year_extractor_func):
    """
    Ingests raw text directly, chunking it similarly to the PDF processor.
    Since there are no physical pages, we will treat chunks as 'segments' or 
    keep page=1 for all, or simulate pages based on length.
    For this implementation, we will treat the whole text as Page 1 but 
    chunk it into manageable semantic blocks.
    """
    points = []
    print(f"Processing text for {filename}...")
    
    # Split by double newline to approximate paragraphs
    paragraphs = raw_text.split('\n\n')
    current_chunk = ""
    chunk_index = 1 # Use this as a pseudo-page number or segment ID
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # Limit chunk size ~1000 chars
        if len(current_chunk) + len(para) > 1000:
            if current_chunk:
                _add_point(points, current_chunk, filename, chunk_index, year_extractor_func, model)
                chunk_index += 1
            current_chunk = para
        else:
            current_chunk += "\n" + para
    
    # Add remaining
    if current_chunk:
        _add_point(points, current_chunk, filename, chunk_index, year_extractor_func, model)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename}")

def _add_point(points_list, text, filename, page_num, year_func, model):
    import uuid
    year = year_func(filename, text)
    embedding = model.encode(text).tolist()
    
    points_list.append(models.PointStruct(
        id=str(uuid.uuid4()),
        vector=embedding,
        payload={
            "text": text,
            "source": filename,
            "page": page_num,
            "year": year
        }
    ))
