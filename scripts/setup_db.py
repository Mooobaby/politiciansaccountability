import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/minutes.db")

def setup_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Reset tables to ensure schema is correct
    c.execute('DROP TABLE IF EXISTS meetings')
    
    # Main meetings table
    c.execute('''
        CREATE TABLE IF NOT EXISTS meetings (
            id TEXT PRIMARY KEY,
            source TEXT,       -- 'winkler' or 'stanley'
            title TEXT,
            date TEXT,         -- YYYY-MM-DD
            year INTEGER,
            filename TEXT,
            text_content TEXT, -- Full text for display
            content_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Votes table
    c.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id TEXT PRIMARY KEY,
            meeting_id TEXT,
            resolution_id TEXT,
            person_name TEXT,
            vote_type TEXT,    -- 'MOVED', 'SECONDED', 'YES', 'NO', 'ABSENT', 'ABSTAIN'
            topic TEXT,        -- Derived from resolution text
            FOREIGN KEY(meeting_id) REFERENCES meetings(id)
        )
    ''')
    
    # FTS Virtual Table for "Ultra" text search
    c.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS meetings_fts USING fts5(
            title,
            text_content,
            content='meetings',
            content_rowid='id' 
        )
    ''')
    # Note: Contentless or external content FTS is tricky with UUIDs as rowids in pure sqlite sometimes.
    # Simpler approach: Just duplicate data for FTS or use a standard integer rowid map.
    # For robust local app, let's just make a standard FTS table that we sync.
    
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
    print(f"Database initialized at {DB_PATH}")

if __name__ == "__main__":
    setup_db()
