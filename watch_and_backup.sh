#!/bin/bash

# watch_and_backup.sh
# Runs auto_backup.sh every 5 minutes.
# Press Ctrl+C to stop.

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "Starting auto-backup loop (every 5 minutes)..."

while true; do
    "$DIR/auto_backup.sh"
    sleep 300
done
