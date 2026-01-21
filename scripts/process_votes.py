import sqlite3
import os
import uuid
import re
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
DB_PATH = os.path.join(ROOT_DIR, "data/minutes.db")
RAW_DIR = os.path.join(ROOT_DIR, "data/raw_pdfs")

def process_votes_2025():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # Get 2025 meetings
    c.execute("SELECT * FROM meetings WHERE year = 2025")
    meetings = c.fetchall()
    print(f"Processing {len(meetings)} meetings from 2025...")
    
    vote_count = 0
    
    for m in meetings:
        # Find raw file
        filename = m['filename']
        source = m['source']
        
        # Try finding the file
        possible_paths = [
            os.path.join(RAW_DIR, f"{source}_minutes", filename),
            os.path.join(RAW_DIR, "winkler_minutes", filename),
            os.path.join(RAW_DIR, "stanley_minutes", filename)
        ]
        
        filepath = None
        for p in possible_paths:
            if os.path.exists(p):
                filepath = p
                break
        
        if not filepath:
            print(f"File not found for {filename}")
            continue
            
        # Read content
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except:
            continue

        # Parse
        if filename.endswith('.html'):
            votes = extract_votes_from_html(content, m['id'])
        else:
            votes = extract_votes_from_text(m['text_content'], m['id'])
            
        # Insert votes
        for v in votes:
            c.execute('''
                INSERT INTO votes (id, meeting_id, resolution_id, person_name, vote_type, topic)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (str(uuid.uuid4()), m['id'], v['res_id'], v['person'], v['type'], v['topic']))
            vote_count += 1
            
    conn.commit()
    conn.close()
    print(f"Inserted {vote_count} vote records.")

def extract_votes_from_html(html, meeting_id):
    soup = BeautifulSoup(html, 'html.parser')
    votes = []
    
    # 1. Find Resolutions (Resolution No:)
    # We iterate text nodes to find "Resolution No:"
    # Then look at siblings/parent for Mover/Seconder
    
    # Better: Split text chunks? HTML structure is messy.
    # Let's try text regex on the *whole text* first for Movers/Seconders
    # Then try to find tables for recorded votes.
    
    text = soup.get_text(separator='\n')
    chunks = re.split(r'(Resolution No:)', text)
    
    for i in range(1, len(chunks), 2):
        res_header = chunks[i]
        content = chunks[i+1]
        
        # ID
        res_id = "Unknown"
        m = re.search(r'^\s*([^\n]+)', content)
        if m: res_id = m.group(1).strip()
        
        # Topic (First few lines after ID)
        topic = content.split('\n')[0][:100] # Simplistic
        
        # Mover
        mover_match = re.search(r'Moved By:\s*([^\n]+)', content)
        if mover_match:
            votes.append({
                "res_id": res_id,
                "person": clean_name(mover_match.group(1)),
                "type": "MOVED",
                "topic": topic
            })
            
        # Seconder
        seconder_match = re.search(r'Seconded By:\s*([^\n]+)', content)
        if seconder_match:
            votes.append({
                "res_id": res_id,
                "person": clean_name(seconder_match.group(1)),
                "type": "SECONDED",
                "topic": topic
            })
            
    # 2. Recorded Votes (Tables)
    # Look for table containing "Vote Box" or "Councillor" and "Yes"
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        # Check header
        headers = [th.get_text().strip().lower() for th in rows[0].find_all(['th', 'td'])]
        if 'yes' in headers and 'no' in headers:
            # Found a vote table
            # Find closest Resolution No? Hard.
            # Assuming sequential...
            
            # Iterate rows
            for row in rows[1:]:
                cols = row.find_all('td')
                if len(cols) < 2: continue
                name = cols[0].get_text().strip()
                
                # Check ticks
                vote_cast = "ABSENT" # Default
                if len(cols) > 1 and cols[1].get_text().strip(): vote_cast = "YES"
                elif len(cols) > 2 and cols[2].get_text().strip(): vote_cast = "NO"
                elif len(cols) > 3 and cols[3].get_text().strip(): vote_cast = "ABSTAIN"
                
                votes.append({
                    "res_id": "Recorded Vote", # Hard to link to res_id without context
                    "person": clean_name(name),
                    "type": vote_cast,
                    "topic": "Recorded Vote"
                })

    return votes

def extract_votes_from_text(text, meeting_id):
    # Fallback for PDFs
    votes = []
    chunks = re.split(r'(Resolution No:)', text)
    for i in range(1, len(chunks), 2):
        content = chunks[i+1]
        res_id = "Unknown"
        m = re.search(r'^\s*([^\n]+)', content)
        if m: res_id = m.group(1).strip()
        
        mover = re.search(r'Moved By:\s*([^\n]+)', content)
        if mover:
            votes.append({"res_id": res_id, "person": clean_name(mover.group(1)), "type": "MOVED", "topic": "Motion"})
            
        seconder = re.search(r'Seconded By:\s*([^\n]+)', content)
        if seconder:
            votes.append({"res_id": res_id, "person": clean_name(seconder.group(1)), "type": "SECONDED", "topic": "Motion"})
            
    return votes

def clean_name(name):
    # Remove titles
    n = name.strip()
    n = re.sub(r'^(Councillor|Mayor|Deputy Mayor|Reeve|Deputy Reeve)\s+', '', n, flags=re.I)
    return n

if __name__ == "__main__":
    process_votes_2025()
