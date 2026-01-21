import os
import requests
import fitz  # pymupdf
import re
import uuid
import sqlite3
try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None
    Image = None

from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

# Shared Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")
QDRANT_PATH = os.path.join(os.path.dirname(__file__), "../qdrant/storage")
DB_PATH = os.path.join(DATA_DIR, "minutes.db")
COLLECTION_NAME = "winkler_minutes"
MODEL_NAME = "all-MiniLM-L6-v2"

# Ensure Paths Exist
os.makedirs(QDRANT_PATH, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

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

def process_file(file_path, model, client, year_extractor_func, source="unknown"):
    """
    Universal dispatcher.
    """
    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()
    
    if ext == '.pdf':
        process_pdf(file_path, filename, model, client, year_extractor_func, source)
    elif ext in ['.html', '.txt', '.md', '.htm']:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        process_text(text, filename, model, client, year_extractor_func, source)
    elif ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
        process_image(file_path, filename, model, client, year_extractor_func, source)
    else:
        print(f"Unsupported file type: {ext} for {filename}")

def _insert_to_sqlite(filename, text, year, source):
    """
    Inserts structured metadata and full text into SQLite for fast keyword search.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Try extract date from filename YYYY_MM_DD
        date_str = None
        match = re.search(r'(\d{4})_(\d{2})_(\d{2})', filename)
        if match:
            date_str = f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
        
        # Check if already exists to avoid duplicates (naive check by filename)
        # Using filename as distinct key for now, though UUID is PK
        c.execute("SELECT id FROM meetings WHERE filename = ?", (filename,))
        existing = c.fetchone()
        
        if existing:
            # Update
            meeting_id = existing[0]
            c.execute('''
                UPDATE meetings SET source=?, title=?, date=?, year=?, text_content=? 
                WHERE id=?
            ''', (source, filename, date_str, year, text, meeting_id))
            
            # Update FTS
            c.execute('DELETE FROM search_index WHERE meeting_id=?', (meeting_id,))
            c.execute('INSERT INTO search_index (meeting_id, title, text_content) VALUES (?, ?, ?)', 
                      (meeting_id, filename, text))
        else:
            # Insert
            meeting_id = str(uuid.uuid4())
            c.execute('''
                INSERT INTO meetings (id, source, title, date, year, filename, text_content) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (meeting_id, source, filename, date_str, year, filename, text))
            
            c.execute('INSERT INTO search_index (meeting_id, title, text_content) VALUES (?, ?, ?)', 
                      (meeting_id, filename, text))
        
        conn.commit()
        conn.close()
        print(f"Indexed {filename} in SQLite.")
    except Exception as e:
        print(f"SQLite Indexing Error for {filename}: {e}")

def process_pdf(pdf_path, filename, model, client, year_extractor_func, source="unknown"):
    """
    Extracts text, chunks it, generates embeddings, uploads to Qdrant AND inserts into SQLite.
    """
    doc = fitz.open(pdf_path)
    points = []
    full_text = []
    
    print(f"Processing PDF {filename}...")
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        
        if not text.strip() and pytesseract:
            try:
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = pytesseract.image_to_string(img)
                print(f"  OCR used for page {page_num+1}")
            except Exception as e:
                print(f"  OCR failed for page {page_num+1}: {e}")

        if not text.strip():
            continue
        
        full_text.append(text)
        _chunk_and_add(points, text, filename, page_num + 1, year_extractor_func, model)

    # Combine all text for SQLite
    complete_text = "\n".join(full_text)
    if complete_text:
        year = year_extractor_func(filename, complete_text)
        _insert_to_sqlite(filename, complete_text, year, source)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename} to Qdrant")

def process_text(raw_text, filename, model, client, year_extractor_func, source="unknown"):
    """
    Ingests raw text directly.
    """
    points = []
    print(f"Processing text for {filename}...")
    _chunk_and_add(points, raw_text, filename, 1, year_extractor_func, model)
    
    # SQLite
    year = year_extractor_func(filename, raw_text)
    _insert_to_sqlite(filename, raw_text, year, source)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename} to Qdrant")

def process_image(image_path, filename, model, client, year_extractor_func, source="unknown"):
    if not pytesseract:
        print(f"Skipping {filename}: Tesseract/Pillow not installed.")
        return

    print(f"Processing Image {filename}...")
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
        if text.strip():
            process_text(text, filename, model, client, year_extractor_func, source)
        else:
            print(f"No text found in {filename}")
    except Exception as e:
        print(f"Error processing image {filename}: {e}")

def _chunk_and_add(points, text, filename, page_num, year_func, model):
    # Basic chunking: Split by paragraphs
    paragraphs = text.split('\n\n')
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # Limit chunk size ~1000 chars
        if len(current_chunk) + len(para) > 1000:
            if current_chunk:
                _add_point(points, current_chunk, filename, page_num, year_func, model)
            current_chunk = para
        else:
            current_chunk += "\n" + para
    
    # Add remaining
    if current_chunk:
        _add_point(points, current_chunk, filename, page_num, year_func, model)

def _add_point(points_list, text, filename, page_num, year_func, model):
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