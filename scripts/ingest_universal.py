import os
import argparse
import re
from ingest_shared import (
    process_file, 
    setup_collection, 
    get_qdrant_client, 
    get_embedding_model,
    DATA_DIR
)

def generic_year_extractor(filename, text_sample):
    # Try filename first
    match = re.search(r'(\d{4})', filename)
    if match:
        return int(match.group(1))
    # Fallback to text
    match = re.search(r'(\d{4})', text_sample[:1000])
    if match:
        return int(match.group(1))
    return 0

def main():
    parser = argparse.ArgumentParser(description="Ingest files recursively from a directory.")
    parser.add_argument("source_dir", help="Directory to scan for files")
    parser.add_argument("--source", default="universal", help="Source tag for the files (e.g. winkler, stanley)")
    args = parser.parse_args()

    source_path = os.path.abspath(args.source_dir)
    if not os.path.exists(source_path):
        print(f"Error: {source_path} does not exist.")
        return

    client = get_qdrant_client()
    model = get_embedding_model()
    setup_collection(client)

    print(f"Scanning {source_path} with source={args.source}...")
    
    count = 0
    for root, _, files in os.walk(source_path):
        for file in files:
            file_path = os.path.join(root, file)
            # Skip hidden files
            if file.startswith('.'):
                continue
                
            process_file(file_path, model, client, generic_year_extractor, source=args.source)
            count += 1
    
    print(f"Processed {count} files.")

if __name__ == "__main__":
    main()
