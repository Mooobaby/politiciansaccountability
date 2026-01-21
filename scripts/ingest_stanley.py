import os
import re
import time
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
from datetime import datetime
from ingest_shared import (
    process_text, 
    setup_collection, 
    get_qdrant_client, 
    get_embedding_model,
    DATA_DIR
)

# Configuration
# "AllNetMeetings" Adapter Configuration
BASE_URL = "https://stanley.allnetmeetings.com/pubs/"
START_URL = "https://stanley.allnetmeetings.com/pubs/minutes.aspx"
# We save HTMLs instead of PDFs
TARGET_DIR = os.path.join(DATA_DIR, "raw_pdfs/stanley_minutes") 

# Ensure directory exists
os.makedirs(TARGET_DIR, exist_ok=True)

def stanley_year_extractor(filename, text_sample):
    # Filename format: YYYY_MM_DD_Title.html
    match = re.search(r'^(\d{4})', filename)
    if match:
        return int(match.group(1))
    return 0

def clean_filename(date_str, title):
    # Convert "December 22, 2025" to "2025_12_22"
    try:
        dt = datetime.strptime(date_str, "%B %d, %Y")
        date_formatted = dt.strftime("%Y_%m_%d")
    except ValueError:
        # Fallback if date parse fails
        date_formatted = re.sub(r'[^\w]', '_', date_str)
    
    safe_title = re.sub(r'[^\w\s-]', '', title).strip().lower()
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    
    return f"{date_formatted}_{safe_title}.html" # Saving as HTML text

def main():
    client = get_qdrant_client()
    model = get_embedding_model()
    setup_collection(client) 
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        print(f"Navigating to {START_URL}")
        page.goto(START_URL)
        
        # 1. Scraping Metadata Loop
        all_meetings = []
        
        while True:
            # Wait for grid to load
            try:
                page.wait_for_selector("table#GridView1", timeout=10000)
            except:
                print("Grid not found or timeout.")
                break
            
            # Scrape rows
            rows = page.query_selector_all("tr.footable-detail-show")
            print(f"Found {len(rows)} meetings on this page.")
            
            for row in rows:
                # Column 0: Link and Title
                link_el = row.query_selector("td:nth-child(1) a")
                # Column 1: Date
                date_el = row.query_selector("td:nth-child(2)")
                
                if link_el and date_el:
                    title = link_el.inner_text().strip()
                    href = link_el.get_attribute("href")
                    date_text = date_el.inner_text().strip()
                    
                    full_url = urljoin(BASE_URL, href)
                    
                    all_meetings.append({
                        "title": title,
                        "date": date_text,
                        "url": full_url
                    })
            
            # Pagination Logic
            # Find the disabled (current) page number
            current_page_el = page.query_selector("#dlPager .aspNetDisabled")
            if not current_page_el:
                print("Could not determine current page. Stopping pagination.")
                break
                
            current_page_num = int(current_page_el.inner_text())
            print(f"Current Page: {current_page_num}")
            
            # Find link for current_page + 1
            # Note: Selectors for text can be brittle.
            next_page_link = None
            # Check all links in pager
            pager_links = page.query_selector_all("#dlPager a")
            for pl in pager_links:
                if pl.inner_text().strip() == str(current_page_num + 1):
                    next_page_link = pl
                    break
            
            if next_page_link:
                print(f"Navigating to page {current_page_num + 1}...")
                next_page_link.click()
                page.wait_for_load_state("networkidle")
                time.sleep(2) 
            else:
                print("No next page found. Pagination complete.")
                break
        
        print(f"Total meetings found: {len(all_meetings)}")
        
        # 2. Processing Loop
        for meeting in all_meetings:
            filename = clean_filename(meeting["date"], meeting["title"])
            local_path = os.path.join(TARGET_DIR, filename)
            
            # Check if processed/exists - though we might want to re-process if we changed logic
            # For now, let's process if file doesn't exist
            if os.path.exists(local_path):
                print(f"Skipping {filename} (already exists)")
                continue
            
            print(f"Processing: {meeting['date']} - {meeting['title']}")
            
            try:
                page.goto(meeting["url"])
                page.wait_for_selector("#form1", timeout=15000)
                
                # Extract text content
                # Ideally, target the main content table or div to avoid navigation noise.
                # Based on stanley_minute_sample.html, content is in #main_Table or .container
                # Let's try to get #main_Table content first, else body.
                
                content_el = page.query_selector("#main_Table")
                if not content_el:
                    content_el = page.query_selector("body")
                
                text_content = content_el.inner_text()
                
                # Save raw text/html for provenance
                with open(local_path, "w", encoding="utf-8") as f:
                    f.write(text_content)
                
                # Ingest directly
                process_text(text_content, filename, model, client, stanley_year_extractor)
                
            except Exception as e:
                print(f"Error processing {meeting['url']}: {e}")

        browser.close()

if __name__ == "__main__":
    main()