from playwright.sync_api import sync_playwright

URL = "https://www.cityofwinkler.ca"

def debug():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print(f"Navigating to {URL}...")
        page.goto(URL)
        page.wait_for_load_state("networkidle")
        
        # Look for "Minutes"
        links = page.query_selector_all("a")
        for link in links:
            text = link.inner_text().lower()
            href = link.get_attribute("href")
            if "minutes" in text or "council" in text:
                print(f"Found candidate: {text} -> {href}")
        
        browser.close()

if __name__ == "__main__":
    debug()
