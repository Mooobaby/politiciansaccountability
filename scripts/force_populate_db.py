import sqlite3
import os
import re
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
DB_PATH = os.path.join(DATA_DIR, "minutes.db")
RAW_DIR = os.path.join(DATA_DIR, "raw_pdfs")

def populate():
    print(f"Populating DB at {DB_PATH} from {RAW_DIR}...")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Ensure schema (just in case)
    c.execute('''
        CREATE TABLE IF NOT EXISTS meetings (
            id TEXT PRIMARY KEY,
            source TEXT,
            title TEXT,
            date TEXT,
            year INTEGER,
            filename TEXT,
            text_content TEXT,
            content_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(meeting_id UNINDEXED, title, text_content)')
    
    count = 0
    for root, _, files in os.walk(RAW_DIR):
        for file in files:
            if file.startswith('.'): continue
            
            # Infer source
            source = "unknown"
            # distinct folder names
            if "stanley_minutes" in root: 
                source = "stanley"
            elif "winkler_minutes" in root: 
                source = "winkler"
            
            # Infer date/year
            year = 0
            date_str = None
            match_year = re.search(r'(\d{4})', file)
            if match_year: year = int(match_year.group(1))
            
            match_date = re.search(r'(\d{4})_(\d{2})_(\d{2})', file)
            if match_date: date_str = f"{match_date.group(1)}-{match_date.group(2)}-{match_date.group(3)}"
            
            # Read Content
            path = os.path.join(root, file)
            text_content = ""
            try:
                # Basic text extraction for PDF? 
                # For this "Browse" feature, we assume text was extracted or we rely on filename for now.
                # If HTML, read it.
                if file.endswith('.html') or file.endswith('.txt'):
                    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                        text_content = f.read()
                # For PDF, we won't do OCR here to keep it fast. We assume ingest did it or we just index metadata.
                # User said "Browse... doesn't work". Metadata is enough for browse.
            except Exception as e:
                print(f"Error reading {file}: {e}")
            
            # Insert
            mid = str(uuid.uuid4())
            c.execute('INSERT INTO meetings (id, source, title, date, year, filename, text_content) VALUES (?, ?, ?, ?, ?, ?, ?)',
                      (mid, source, file, date_str, year, file, text_content))
            c.execute('INSERT INTO search_index (meeting_id, title, text_content) VALUES (?, ?, ?)',
                      (mid, file, text_content))
            count += 1
            
    conn.commit()
    conn.close()
    print(f"Populated {count} records.")

if __name__ == "__main__":
    populate()
