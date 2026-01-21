#!/bin/bash

# Configuration
REPO_DIR="/mnt/agent_workspace/workspace/test/ilovecanada/winkler_agent"
BACKUP_INTERVAL=1200 # 20 minutes

echo "Starting Automatic Granular Backup System..."
echo "Interval: every 20 minutes"

while true; do
    cd "$REPO_DIR"
    
    # Check for changes
    if [[ -n $(git status -s) ]]; then
        TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
        VERSION_NAME="v_$TIMESTAMP"
        
        echo "[$TIMESTAMP] Changes detected. Creating backup version: $VERSION_NAME"
        
        # Create a new branch for this granular backup
        git checkout -b "$VERSION_NAME"
        
        # Add and commit
        git add .
        git commit -m "Automated Granular Backup: $TIMESTAMP"
        
        # Attempt to push to GitHub (will succeed once gh auth is fixed)
        git push origin "$VERSION_NAME" > /dev/null 2>&1
        
        # Switch back to main for continued work
        git checkout main
        
        echo "[$TIMESTAMP] Backup complete."
    else
        echo "$(date) - No changes to backup."
    fi
    
    sleep $BACKUP_INTERVAL
done
