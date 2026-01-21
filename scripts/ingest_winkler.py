import os
import re
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
from ingest_shared import (
    download_file, 
    process_pdf, 
    setup_collection, 
    get_qdrant_client, 
    get_embedding_model,
    DATA_DIR
)

# Configuration
BASE_URL = "https://www.cityofwinkler.ca"
START_URL = "https://www.cityofwinkler.ca/p/council-minutes-archive"
TARGET_DIR = os.path.join(DATA_DIR, "raw_pdfs/winkler_minutes")

# Ensure directory exists
os.makedirs(TARGET_DIR, exist_ok=True)

def winkler_year_extractor(filename, text_sample):
    # Try filename first: "2024-01-15_minutes.pdf"
    match = re.search(r'(\d{4})', filename)
    if match:
        return int(match.group(1))
    # Fallback to text sample
    match = re.search(r'(\d{4})', text_sample[:500])
    if match:
        return int(match.group(1))
    return 0

def clean_filename(text):
    # Clean up link text to make a valid filename
    # e.g. "2011-01-11 - Meeting Minutes January 11, 2011" -> "2011-01-11_Meeting_Minutes.pdf"
    safe_text = re.sub(r'[^\w\s-]', '', text).strip().lower()
    safe_text = re.sub(r'[-\s]+', '_', safe_text)
    return f"{safe_text}.pdf"

def main():
    client = get_qdrant_client()
    model = get_embedding_model()
    setup_collection(client)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"Navigating to {START_URL}")
        page.goto(START_URL)

        # Wait for content to load
        try:
            # Wait for the file list or specific PDF links
            page.wait_for_selector("a.file-pdf", timeout=10000)
        except:
            print("Timeout waiting for PDFs")
            # Dump content for debugging if it fails again
            # print(page.content())
            browser.close()
            return

        # Find all PDF links
        links = page.query_selector_all("a.file-pdf")
        print(f"Found {len(links)} PDF links.")

        for link in links:
            url = link.get_attribute("href")
            text = link.inner_text()
            
            if not url:
                continue
            
            if not url.startswith("http"):
                url = urljoin(BASE_URL, url)
            
            # Generate a filename from the link text because URL is generic
            filename = clean_filename(text)
            
            local_path = download_file(url, TARGET_DIR, filename)
            
            if local_path:
                process_pdf(local_path, filename, model, client, winkler_year_extractor, source="winkler")

        browser.close()

if __name__ == "__main__":
    main()
