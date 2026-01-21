from playwright.sync_api import sync_playwright
import time

def verify():
    print("Starting verification...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # 1. Check Homepage Load
        print("Navigating to http://localhost:3000")
        try:
            page.goto("http://localhost:3000", timeout=10000)
        except Exception as e:
            print(f"Failed to load page: {e}")
            return

        page.wait_for_load_state("networkidle")
        print("Page loaded.")
        
        # 2. Check Browse Mode Results (should load automatically)
        # Look for cards
        try:
            page.wait_for_selector(".bg-white", timeout=5000)
            cards = page.query_selector_all(".bg-white")
            print(f"Browse Mode: Found {len(cards)} meeting cards.")
            if len(cards) > 0:
                print("SUCCESS: Browse mode is working.")
            else:
                print("FAILURE: Browse mode found 0 cards (DB empty?).")
        except:
            print("FAILURE: Timeout waiting for Browse mode cards.")

        # 3. Test Keyword Search
        print("Testing Keyword Search 'road'...")
        page.fill("input[type='text']", "road")
        page.click("button[type='submit']")
        time.sleep(2)
        cards = page.query_selector_all(".bg-white")
        print(f"Keyword Search 'road': Found {len(cards)} results.")
        
        # 4. Test Semantic Search
        print("Testing Semantic Search...")
        # Click Tab
        page.click("button:text('AI Semantic Search')")
        time.sleep(1)
        # Search again (input is preserved)
        page.click("button[type='submit']")
        
        try:
            # Wait for AI results (might be slower)
            page.wait_for_selector(".border-blue-50", timeout=10000)
            ai_cards = page.query_selector_all(".border-blue-50")
            print(f"Semantic Search: Found {len(ai_cards)} AI results.")
            if len(ai_cards) > 0:
                print("SUCCESS: Semantic search is working.")
            else:
                print("FAILURE: Semantic search found 0 results.")
        except:
             print("FAILURE: Timeout waiting for Semantic results.")

        browser.close()

if __name__ == "__main__":
    verify()
