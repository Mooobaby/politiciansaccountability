import os
import requests
import sqlite3
import time
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DB_PATH = os.path.join(ROOT_DIR, "data/minutes.db")

def check_db():
    print(f"[DB] Checking {DB_PATH}...")
    if not os.path.exists(DB_PATH):
        print("❌ DB File missing!")
        return False
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT count(*) FROM meetings")
        meetings = c.fetchone()[0]
        c.execute("SELECT count(*) FROM people")
        people = c.fetchone()[0]
        conn.close()
        print(f"✅ DB Healthy: {meetings} meetings, {people} people.")
        return meetings > 0
    except Exception as e:
        print(f"❌ DB Error: {e}")
        return False

def check_api():
    print("[API] Checking http://localhost:8000...")
    try:
        # Check Meetings
        r = requests.get("http://localhost:8000/meetings?limit=1", timeout=5)
        if r.status_code != 200:
            print(f"❌ API /meetings returned {r.status_code}")
            return False
        data = r.json()
        if not isinstance(data, list) or len(data) == 0:
            print("❌ API /meetings returned empty list!")
            return False
        print("✅ API /meetings OK")

        # Check Stats
        r = requests.get("http://localhost:8000/stats/members", timeout=5)
        if r.status_code != 200:
            print(f"❌ API /stats/members returned {r.status_code}")
            return False
        data = r.json()
        if not isinstance(data, list) or len(data) == 0:
            print("❌ API /stats/members returned empty list!")
            return False
        print(f"✅ API /stats/members OK ({len(data)} members found)")
        return True
    except Exception as e:
        print(f"❌ API Connection Error: {e}")
        return False

def check_frontend():
    print("[Frontend] Checking http://localhost:3000...")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            response = page.goto("http://localhost:3000", timeout=10000)
            if not response.ok:
                print(f"❌ Frontend returned {response.status}")
                return False
            
            page.wait_for_load_state("networkidle")
            
            # Check for specific content (not just 'loading')
            content = page.content()
            if "No documents found" in content and "Loading" not in content:
                 print("⚠️ Frontend loaded but shows 'No documents found'.")
                 # This counts as a partial failure of the data pipeline integration
                 return False
            
            # Check for a known element from the new design
            if page.is_visible("text=Council Archives") or page.is_visible("text=Politician Stats"):
                print("✅ Frontend Loaded & Content Visible")
                return True
            else:
                print("❌ Frontend Loaded but key elements missing.")
                return False
            browser.close()
    except Exception as e:
        print(f"❌ Frontend Error: {e}")
        return False

def run_health_check():
    print("--- SYSTEM HEALTH CHECK ---")
    db_ok = check_db()
    api_ok = False
    front_ok = False
    
    if db_ok:
        api_ok = check_api()
    
    if api_ok:
        front_ok = check_frontend()
        
    if db_ok and api_ok and front_ok:
        print("\n🚀 SYSTEM IS HEALTHY 🚀")
        exit(0)
    else:
        print("\n💥 SYSTEM HAS FAILURES 💥")
        exit(1)

if __name__ == "__main__":
    run_health_check()
