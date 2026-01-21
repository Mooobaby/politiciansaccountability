from playwright.sync_api import sync_playwright

URL = "https://www.cityofwinkler.ca/p/city-council"

def debug():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"Navigating to {URL}...")
        page.goto(URL)
        page.wait_for_load_state("networkidle")
        
        # Check for PDF links
        links = page.query_selector_all("a")
        print(f"Found {len(links)} links.")
        
        count_2024 = 0
        count_2025 = 0
        
        for link in links:
            href = link.get_attribute("href")
            text = link.inner_text().strip()
            
            if href and ".pdf" in href:
                print(f"PDF Found: {text} -> {href}")
                if "2024" in text or "2024" in href: count_2024 += 1
                if "2025" in text or "2025" in href: count_2025 += 1
                
        print(f"2024 PDFs: {count_2024}")
        print(f"2025 PDFs: {count_2025}")
        
        browser.close()

if __name__ == "__main__":
    debug()
