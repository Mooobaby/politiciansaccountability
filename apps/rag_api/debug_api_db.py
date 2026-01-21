import os
import sqlite3

# Copy from main.py
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
DB_PATH = os.path.join(ROOT_DIR, "winkler_agent/data/minutes.db")

print(f"Checking DB at: {DB_PATH}")

if not os.path.exists(DB_PATH):
    print("File missing!")
else:
    print(f"File size: {os.path.getsize(DB_PATH)}")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT count(*) FROM meetings")
        print(f"Count: {c.fetchone()}")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")
