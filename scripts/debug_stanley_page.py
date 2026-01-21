from playwright.sync_api import sync_playwright

def debug_stanley():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        print("Navigating to https://rmofstanley.ca/council-meeting-minutes")
        page.goto("https://rmofstanley.ca/council-meeting-minutes")
        page.wait_for_load_state("networkidle")
        
        content = page.content()
        with open("winkler_agent/debug_stanley.html", "w") as f:
            f.write(content)
        
        links = page.query_selector_all("a")
        print(f"Found {len(links)} links on the page.")
        for link in links:
            href = link.get_attribute("href")
            text = link.inner_text().strip()
            if href and (".pdf" in href.lower() or "minutes" in text.lower()):
                print(f"Link: {text} -> {href}")
        
        browser.close()

if __name__ == "__main__":
    debug_stanley()