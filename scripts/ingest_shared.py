import os
import requests
import fitz  # pymupdf
import re
import uuid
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

def process_file(file_path, model, client, year_extractor_func):
    """
    Universal dispatcher.
    """
    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()
    
    if ext == '.pdf':
        process_pdf(file_path, filename, model, client, year_extractor_func)
    elif ext in ['.html', '.txt', '.md', '.htm']:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        process_text(text, filename, model, client, year_extractor_func)
    elif ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
        process_image(file_path, filename, model, client, year_extractor_func)
    else:
        print(f"Unsupported file type: {ext} for {filename}")

def process_pdf(pdf_path, filename, model, client, year_extractor_func):
    """
    Extracts text, chunks it, generates embeddings, and uploads to Qdrant.
    year_extractor_func: function that takes (filename, text) and returns an int year.
    """
    doc = fitz.open(pdf_path)
    points = []
    
    print(f"Processing PDF {filename}...")
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        
        # If text is empty, try OCR (if tesseract available)
        if not text.strip() and pytesseract:
            try:
                # Convert PDF page to image (pixmap)
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = pytesseract.image_to_string(img)
                print(f"  OCR used for page {page_num+1}")
            except Exception as e:
                print(f"  OCR failed for page {page_num+1}: {e}")

        if not text.strip():
            continue
            
        _chunk_and_add(points, text, filename, page_num + 1, year_extractor_func, model)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename}")

def process_text(raw_text, filename, model, client, year_extractor_func):
    """
    Ingests raw text directly.
    """
    points = []
    print(f"Processing text for {filename}...")
    _chunk_and_add(points, raw_text, filename, 1, year_extractor_func, model)

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Upserted {len(points)} chunks for {filename}")

def process_image(image_path, filename, model, client, year_extractor_func):
    if not pytesseract:
        print(f"Skipping {filename}: Tesseract/Pillow not installed.")
        return

    print(f"Processing Image {filename}...")
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
        if text.strip():
            process_text(text, filename, model, client, year_extractor_func)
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