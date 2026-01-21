import re
from bs4 import BeautifulSoup

def analyze_meeting_html(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    text = soup.get_text(separator='\n')
    
    # 1. Extract Attendees
    attendees = []
    present_section = soup.find(string=re.compile("Present:", re.I))
    if present_section:
        present_line = present_section.find_parent().get_text().strip()
        names_text = re.sub(r'Present:?', '', present_line, flags=re.I).strip()
        raw_names = [n.strip() for n in names_text.split(',')]
        # Simple heuristic to clean up titles
        clean_names = []
        for n in raw_names:
            n = n.replace('\n', ' ').strip()
            if len(n) > 2 and "City of Winkler" not in n:
                clean_names.append(n)
        attendees = clean_names

    # 2. Extract Resolutions
    chunks = re.split(r'(Resolution No:)', text)
    parsed_resolutions = []
    
    for i in range(1, len(chunks), 2):
        content = chunks[i+1]
        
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
        
        # Extract Text (Simple)
        res_text = ""
        be_it = re.search(r'BE IT RESOLVED THAT(.*?)(CARRIED|DEFEATED|$)', content, re.DOTALL | re.IGNORECASE)
        if be_it:
            res_text = be_it.group(1).strip()

        parsed_resolutions.append({
            "id": res_id,
            "mover": mover.group(1).strip() if mover else None,
            "seconder": seconder.group(1).strip() if seconder else None,
            "status": status,
            "text": res_text
        })

    return {
        "attendees": attendees,
        "resolutions": parsed_resolutions
    }
