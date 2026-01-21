#!/bin/bash

# auto_backup.sh
# Commits all changes to the local git repository with a timestamp.
# Run this in the background or via cron to prevent data loss.

# Directory of the script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Check for changes
if [[ -n $(git status -s) ]]; then
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    echo "[$TIMESTAMP] Changes detected. Committing..."
    
    git add .
    git commit -m "Auto-backup: $TIMESTAMP"
    
    echo "[$TIMESTAMP] Backup complete."
else
    echo "No changes to commit."
fi
