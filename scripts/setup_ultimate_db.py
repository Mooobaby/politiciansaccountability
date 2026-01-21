import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
DB_PATH = os.path.join(DATA_DIR, "minutes.db")

def setup_ultimate_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 1. PEOPLE: The central entities (Politicians, Staff, Public)
    c.execute('DROP TABLE IF EXISTS people')
    c.execute('''
        CREATE TABLE people (
            id TEXT PRIMARY KEY,
            name TEXT UNIQUE,
            role TEXT,          -- 'Council', 'Mayor', 'Staff', 'Public'
            first_seen TEXT,    -- Date
            last_seen TEXT      -- Date
        )
    ''')

    # 2. MEETINGS: The container events
    c.execute('DROP TABLE IF EXISTS meetings')
    c.execute('''
        CREATE TABLE meetings (
            id TEXT PRIMARY KEY,
            source TEXT,        -- 'winkler', 'stanley'
            title TEXT,
            date TEXT,          -- YYYY-MM-DD
            year INTEGER,
            filename TEXT,
            full_text TEXT,     -- Raw content for context
            url TEXT            -- Link to source if available
        )
    ''')

    # 3. AGENDA_ITEMS: Specific topics/resolutions within a meeting
    c.execute('DROP TABLE IF EXISTS agenda_items')
    c.execute('''
        CREATE TABLE agenda_items (
            id TEXT PRIMARY KEY,
            meeting_id TEXT,
            item_order INTEGER, -- 1, 2, 3...
            title TEXT,         -- "7.1 By-Law 2264"
            content TEXT,       -- The text description
            resolution_id TEXT, -- "2025-123"
            status TEXT,        -- "CARRIED", "DEFEATED", "TABLED"
            FOREIGN KEY(meeting_id) REFERENCES meetings(id)
        )
    ''')

    # 4. ACTIONS: The atomic unit of accountability
    c.execute('DROP TABLE IF EXISTS actions')
    c.execute('''
        CREATE TABLE actions (
            id TEXT PRIMARY KEY,
            meeting_id TEXT,
            item_id TEXT,
            person_id TEXT,
            action_type TEXT,   -- 'ATTENDED', 'MOVED', 'SECONDED', 'VOTE_YES', 'VOTE_NO', 'VOTE_ABSENT', 'SPOKE'
            content TEXT,       -- What they said, or the motion text they moved
            sentiment TEXT,     -- Future use: 'Positive', 'Negative', 'Neutral'
            FOREIGN KEY(meeting_id) REFERENCES meetings(id),
            FOREIGN KEY(item_id) REFERENCES agenda_items(id),
            FOREIGN KEY(person_id) REFERENCES people(id)
        )
    ''')

    # 5. SEARCH INDEX: Keep FTS for general queries
    c.execute('DROP TABLE IF EXISTS search_index')
    c.execute('''
        CREATE VIRTUAL TABLE search_index USING fts5(
            meeting_id UNINDEXED,
            title,
            text_content
        )
    ''')

    conn.commit()
    conn.close()
    print(f"Ultimate Database Schema initialized at {DB_PATH}")

if __name__ == "__main__":
    setup_ultimate_db()
