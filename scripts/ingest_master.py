import os
import subprocess
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))

def run_script(name):
    print(f"\n>>> Running {name}...")
    path = os.path.join(SCRIPTS_DIR, name)
    
    # Run from SCRIPTS_DIR so imports work
    # Add SCRIPTS_DIR to PYTHONPATH just in case
    env = os.environ.copy()
    env["PYTHONPATH"] = SCRIPTS_DIR + os.pathsep + env.get("PYTHONPATH", "")
    
    result = subprocess.run([sys.executable, name], cwd=SCRIPTS_DIR, env=env)
    if result.returncode != 0:
        print(f"❌ {name} failed with code {result.returncode}")
    else:
        print(f"✅ {name} completed.")

def main():
    print("=== STARTING MASTER INGESTION ===")
    
    # 0. Cleanup Locks
    lock_path = os.path.abspath(os.path.join(SCRIPTS_DIR, "../qdrant/storage/.lock"))
    if os.path.exists(lock_path):
        print(f"Removing stale lock: {lock_path}")
        os.remove(lock_path)
    
    # 1. Setup DB
    run_script("setup_ultimate_db.py")
    
    # 2. Ingest Data (Scrapers + Qdrant)
    # These update the raw files and populate Vector DB
    # Note: They verify if files exist, so they are idempotent
    run_script("ingest_stanley.py")
    run_script("ingest_winkler_recent.py")
    # run_script("ingest_winkler.py") # Skip for speed unless needed, PDF ingest is slow. 
    # Assuming Winkler PDFs 2011-2014 are already there.
    
    # 3. Deep Analysis (SQLite Relational)
    # This reads the raw files produced above and populates SQL
    run_script("ingest_deep_analysis.py")
    
    # 4. Verify
    run_script("health_check.py")
    
    print("=== MASTER INGESTION COMPLETE ===")

if __name__ == "__main__":
    main()

