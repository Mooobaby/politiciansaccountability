from playwright.sync_api import sync_playwright

URL = "https://www.cityofwinkler.ca/p/council-minutes-archive"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(URL)
    # Just wait a fixed time to let JS load
    page.wait_for_timeout(5000)
    print(page.content())
    browser.close()
