import os
import re
import json
from bs4 import BeautifulSoup

def analyze_meeting_html(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'html.parser')
    text = soup.get_text(separator='\n')
    
    # 1. Extract Attendees
    attendees = []
    present_section = soup.find(string=re.compile("Present:", re.I))
    if present_section:
        # Navigate up/down to find the full text?
        # Usually it's in a wrapper.
        # Let's just use the text line.
        present_line = present_section.find_parent().get_text().strip()
        # Clean up: "Present: Mayor X, ..."
        names_text = re.sub(r'Present:?', '', present_line, flags=re.I).strip()
        # Split by comma
        raw_names = [n.strip() for n in names_text.split(',')]
        # Filter junk
        attendees = [n for n in raw_names if len(n) > 2]

    # 2. Extract Resolutions & Votes
    resolutions = []
    
    # Strategy: Find "Resolution No:" text nodes
    # For each, find "Moved By", "Seconded By", "BE IT RESOLVED", "CARRIED/DEFEATED"
    # Also look for "Vote Box" tables nearby.
    
    # We'll iterate through text or elements?
    # Elements is better for Tables.
    
    # Find all elements containing "Resolution No:"
    res_nodes = soup.find_all(string=re.compile("Resolution No:", re.I))
    
    for res_node in res_nodes:
        res_container = res_node.find_parent('div') or res_node.find_parent('p') or res_node.find_parent('td')
        if not res_container: continue
        
        # Search surrounding elements for details
        # This is heuristic and brittle but works for consistent templates
        
        # Get plain text of the container and siblings?
        # Let's grab a chunk of text starting from this node
        
        # Better: Scan the text lines around this point?
        pass

    # Simplified Text-Based Parsing for MVP
    # Split text by "Resolution No:"
    chunks = re.split(r'(Resolution No:)', text)
    
    parsed_resolutions = []
    
    for i in range(1, len(chunks), 2):
        header = chunks[i] # "Resolution No:"
        content = chunks[i+1] # The rest
        
        # Extract ID
        res_id_match = re.search(r'^\s*([^\n]+)', content)
        res_id = res_id_match.group(1).strip() if res_id_match else "Unknown"
        
        # Extract Mover/Seconder
        mover = re.search(r'Moved By:\s*([^\n]+)', content)
        seconder = re.search(r'Seconded By:\s*([^\n]+)', content)
        
        # Extract Status
        status = "Unknown"
        if "CARRIED" in content: status = "CARRIED"
        elif "DEFEATED" in content: status = "DEFEATED"
        
        # Extract Full Text (Heuristic: Between "BE IT RESOLVED" and "CARRIED" or next number)
        # resolution_text_match = re.search(r'BE IT RESOLVED(.*?)(CARRIED|DEFEATED|$)', content, re.DOTALL)
        
        # Check for Vote Table
        votes = {}
        if "Vote Box" in content:
            # This is hard to parse from text string if formatting is lost.
            # But the table structure in HTML is "Vote Box | Yes | No..."
            # Let's try to parse the HTML table corresponding to this resolution.
            # We need to link text position to HTML node. Hard.
            pass
            
        parsed_resolutions.append({
            "id": res_id,
            "mover": mover.group(1).strip() if mover else None,
            "seconder": seconder.group(1).strip() if seconder else None,
            "status": status
        })

    return {
        "attendees": attendees,
        "resolutions": parsed_resolutions
    }

import sys

# ... (rest of code)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        file = sys.argv[1]
    else:
        # Default for testing
        file = "data/raw_pdfs/winkler_minutes/2021_05_11_council_meeting.html"
        
    if os.path.exists(file):
        data = analyze_meeting_html(file)
        print(json.dumps(data, indent=2))
    else:
        print("File not found")
