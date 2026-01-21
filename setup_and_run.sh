#!/bin/bash
set -e

# Define paths
VENV_DIR="/mnt/agent_workspace/workspace/test/ilovecanada/winkler_agent/venv"
DATA_DIR="/mnt/agent_workspace/workspace/test/ilovecanada/winkler_agent/data"

echo "Setting up Winkler Agent in Ramdisk environment..."

# Create venv if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment in $VENV_DIR..."
    python3 -m venv "$VENV_DIR"
fi

# Activate venv
source "$VENV_DIR/bin/activate"

# Upgrade pip
pip install --upgrade pip

# Install dependencies
echo "Installing Python dependencies..."
pip install playwright pypdf requests beautifulsoup4 pytesseract pdf2image

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

# Run the agent
echo "Starting the agent..."
python main.py
