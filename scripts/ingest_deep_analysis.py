import sqlite3
import os
import uuid
import re
from bs4 import BeautifulSoup
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DB_PATH = os.path.join(ROOT_DIR, "data/minutes.db")
RAW_DIR = os.path.join(ROOT_DIR, "data/raw_pdfs")

# Known Entities (Canonical Names)
KNOWN_PEOPLE = {
    # Winkler
    "Henry Siemens": ["Mayor Henry Siemens", "Henry Siemens", "H. Siemens"],
    "Martin Harder": ["Mayor Martin Harder", "Martin Harder"],
    "Andrew Froese": ["Deputy Mayor Andrew Froese", "Andrew Froese", "Councillor Andrew Froese"],
    "Marvin Plett": ["Councillor Marvin Plett", "Marvin Plett"],
    "Don Fehr": ["Councillor Don Fehr", "Don Fehr"],
    "Michael Grenier": ["Councillor Michael Grenier", "Michael Grenier"],
    "Karina Bueckert": ["Councillor Karina Bueckert", "Karina Bueckert"],
    "Don Friesen": ["Councillor Don Friesen", "Don Friesen"],
    "Peter Froese": ["Councillor Peter Froese", "Peter Froese"],
    # Stanley
    "Ike Friesen": ["Reeve Ike Friesen", "Ike Friesen"],
    "Pete Froese": ["Deputy Reeve Pete Froese", "Pete Froese"],
    "Bob Giesbrecht": ["Councillor Bob Giesbrecht", "Bob Giesbrecht"],
    "Jon Goertzen": ["Councillor Jon Goertzen", "Jon Goertzen"],
    "Bitz Loewen": ["Councillor Bitz Loewen", "Bitz Loewen"],
    "Ray Unrau": ["Councillor Ray Unrau", "Ray Unrau"],
    "Josh Zacharias": ["Councillor Josh Zacharias", "Josh Zacharias"],
    "Alfred Loewen": ["Councillor Alfred Loewen", "Alfred Loewen"],
}

def normalize_name(raw_name):
    clean = raw_name.strip().replace('\n', ' ').replace(',', '')
    for canonical, aliases in KNOWN_PEOPLE.items():
        if clean in aliases or any(alias in clean for alias in aliases):
            return canonical
    return clean # Return raw if not found (e.g. Staff/Public)

def ingest_deep():
    print("Starting Deep Analysis Ingestion...")
    # Initialize DB
    import setup_ultimate_db
    setup_ultimate_db.setup_ultimate_db()
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Pre-populate People
    for name in KNOWN_PEOPLE.keys():
        pid = str(uuid.uuid4())
        # Check exists
        c.execute("INSERT OR IGNORE INTO people (id, name, role) VALUES (?, ?, ?)", 
                  (pid, name, "Council"))

    count = 0
    for root, _, files in os.walk(RAW_DIR):
        for file in files:
            if file.startswith('.'): continue
            
            # 1. Parse Metadata
            source = "winkler" if "winkler" in root else "stanley"
            match_date = re.search(r'(\d{4})_(\d{2})_(\d{2})', file)
            date_str = f"{match_date.group(1)}-{match_date.group(2)}-{match_date.group(3)}" if match_date else "1970-01-01"
            year = int(match_date.group(1)) if match_date else 0
            
            # Read content
            path = os.path.join(root, file)
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except: continue

            # 2. Insert Meeting
            meeting_id = str(uuid.uuid4())
            c.execute("INSERT INTO meetings (id, source, title, date, year, filename, full_text) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (meeting_id, source, file, date_str, year, file, content))
            
            # 3. Analyze Content
            if file.endswith('.html'):
                analyze_html(content, meeting_id, c)
            else:
                analyze_text(content, meeting_id, c)
                
            count += 1
            if count % 10 == 0: print(f"Processed {count} meetings...")

    conn.commit()
    conn.close()
    print("Deep Analysis Complete.")

def analyze_html(html, meeting_id, c):
    soup = BeautifulSoup(html, 'html.parser')
    text = soup.get_text(separator='\n')
    
    # A. Attendance
    present_node = soup.find(string=re.compile("Present:", re.I))
    if present_node:
        line = present_node.find_parent().get_text().strip()
        names = re.sub(r'Present:?', '', line, flags=re.I).split(',')
        for n in names:
            name = normalize_name(n)
            person_id = get_or_create_person(c, name)
            record_action(c, meeting_id, None, person_id, "ATTENDED", "Present at meeting")

    # B. Resolutions (Agenda Items)
    # Split by "Resolution No:" or numbered items? 
    # Resolution No is safest for votes.
    chunks = re.split(r'(Resolution No:)', text)
    
    for i in range(1, len(chunks), 2):
        res_header = chunks[i]
        content = chunks[i+1]
        
        # Details
        res_id_match = re.search(r'^\s*([^\n]+)', content)
        res_code = res_id_match.group(1).strip() if res_id_match else "Unknown"
        
        # Extract meaningful text (Motion content)
        motion_text = ""
        m = re.search(r'BE IT RESOLVED THAT(.*?)(CARRIED|DEFEATED|$)', content, re.DOTALL | re.IGNORECASE)
        if m: motion_text = m.group(1).strip()
        
        # Create Item
        item_id = str(uuid.uuid4())
        status = "CARRIED" if "CARRIED" in content else "UNKNOWN"
        c.execute("INSERT INTO agenda_items (id, meeting_id, resolution_id, content, status) VALUES (?, ?, ?, ?, ?)",
                  (item_id, meeting_id, res_code, motion_text, status))
        
        # Extract Mover/Seconder Actions
        mover_match = re.search(r'Moved By:\s*([^\n]+)', content)
        if mover_match:
            p_id = get_or_create_person(c, normalize_name(mover_match.group(1)))
            record_action(c, meeting_id, item_id, p_id, "MOVED", motion_text)
            
        seconder_match = re.search(r'Seconded By:\s*([^\n]+)', content)
        if seconder_match:
            p_id = get_or_create_person(c, normalize_name(seconder_match.group(1)))
            record_action(c, meeting_id, item_id, p_id, "SECONDED", motion_text)

        # Extract "Spoke" events (Simple heuristic: "Name said/asked")
        # This scans the text of the item for names
        for name in KNOWN_PEOPLE.keys():
            if name in content and "Moved By" not in content and "Seconded By" not in content:
                # Check for verbs? For now, just mention = spoke/involved
                # record_action(c, meeting_id, item_id, get_or_create_person(c, name), "MENTIONED", "Mentioned in discussion")
                pass

def analyze_text(text, meeting_id, c):
    # Regex based extraction for PDFs
    chunks = re.split(r'(Resolution No:)', text)
    
    for i in range(1, len(chunks), 2):
        res_header = chunks[i]
        content = chunks[i+1]
        
        res_id_match = re.search(r'^\s*([^\n]+)', content)
        res_code = res_id_match.group(1).strip() if res_id_match else "Unknown"
        
        motion_text = ""
        m = re.search(r'BE IT RESOLVED THAT(.*?)(CARRIED|DEFEATED|$)', content, re.DOTALL | re.IGNORECASE)
        if m: motion_text = m.group(1).strip()
        
        item_id = str(uuid.uuid4())
        status = "CARRIED" if "CARRIED" in content else "UNKNOWN"
        c.execute("INSERT INTO agenda_items (id, meeting_id, resolution_id, content, status) VALUES (?, ?, ?, ?, ?)",
                  (item_id, meeting_id, res_code, motion_text, status))
        
        mover_match = re.search(r'Moved By:\s*([^\n]+)', content)
        if mover_match:
            p_id = get_or_create_person(c, normalize_name(mover_match.group(1)))
            record_action(c, meeting_id, item_id, p_id, "MOVED", motion_text)
            
        seconder_match = re.search(r'Seconded By:\s*([^\n]+)', content)
        if seconder_match:
            p_id = get_or_create_person(c, normalize_name(seconder_match.group(1)))
            record_action(c, meeting_id, item_id, p_id, "SECONDED", motion_text)

def get_or_create_person(c, name):
    if len(name) < 3: return None
    c.execute("SELECT id FROM people WHERE name = ?", (name,))
    row = c.fetchone()
    if row: return row[0]
    
    new_id = str(uuid.uuid4())
    c.execute("INSERT INTO people (id, name, role) VALUES (?, ?, ?)", (new_id, name, "Unknown"))
    return new_id

def record_action(c, mid, iid, pid, type, content):
    if not pid: return
    aid = str(uuid.uuid4())
    c.execute("INSERT INTO actions (id, meeting_id, item_id, person_id, action_type, content) VALUES (?, ?, ?, ?, ?, ?)",
              (aid, mid, iid, pid, type, content))

if __name__ == "__main__":
    ingest_deep()
