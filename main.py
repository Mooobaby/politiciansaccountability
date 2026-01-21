import os
import requests
import sqlite3
import pytesseract
from playwright.sync_api import sync_playwright
from pdf2image import convert_from_path
from pypdf import PdfReader
from urllib.parse import urljoin

BASE_URL = "https://www.cityofwinkler.ca"
START_URL = "https://www.cityofwinkler.ca/p/council-minutes-archive"
DATA_DIR = "data"
DOWNLOAD_DIR = os.path.join(DATA_DIR, "downloads")
DB_PATH = os.path.join(DATA_DIR, "minutes.db")

def setup_db():
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS minutes
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  filename TEXT,
                  url TEXT,
                  content TEXT,
                  processed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    return conn

def download_file(url, filename):
    local_path = os.path.join(DOWNLOAD_DIR, filename)
    if os.path.exists(local_path):
        print(f"File {filename} already exists. Skipping download.")
        return local_path
    
    print(f"Downloading {url}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Downloaded {filename}")
        return local_path
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return None

def extract_text_from_pdf(pdf_path):
    text = ""
    # Try pypdf first (faster, for native PDFs)
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception as e:
        print(f"pypdf extraction failed for {pdf_path}: {e}")

    # If text is very short, assume scanned/handwritten and use OCR
    if len(text.strip()) < 50:
        print(f"Low text content detected in {pdf_path}. Attempting OCR...")
        try:
            images = convert_from_path(pdf_path)
            ocr_text = ""
            for i, image in enumerate(images):
                print(f"OCR processing page {i+1}...")
                ocr_text += pytesseract.image_to_string(image) + "\n"
            text = ocr_text
        except Exception as e:
            print(f"OCR failed for {pdf_path}: {e}")
    
    return text

def main():
    conn = setup_db()
    c = conn.cursor()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"Navigating to {START_URL}")
        page.goto(START_URL)

        # Wait for content to load
        page.wait_for_selector("a[href$='.pdf']")

        # Find all PDF links
        links = page.query_selector_all("a[href$='.pdf']")
        print(f"Found {len(links)} PDF links.")

        for link in links:
            url = link.get_attribute("href")
            if not url:
                continue
            
            # Handle relative URLs
            if not url.startswith("http"):
                url = urljoin(BASE_URL, url)
            
            filename = url.split("/")[-1]
            
            # Check if already processed
            c.execute("SELECT id FROM minutes WHERE url=?", (url,))
            if c.fetchone():
                print(f"Already processed {filename}. Skipping.")
                continue

            # Download
            local_path = download_file(url, filename)
            if not local_path:
                continue

            # Process
            print(f"Processing {filename}...")
            content = extract_text_from_pdf(local_path)
            
            # Save to DB
            c.execute("INSERT INTO minutes (filename, url, content) VALUES (?, ?, ?)",
                      (filename, url, content))
            conn.commit()
            print(f"Saved {filename} to database.")

        browser.close()
    conn.close()

if __name__ == "__main__":
    main()
