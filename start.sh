#!/bin/bash

# SpritzMining Startup Script
# This script activates the virtual environment and starts the Flask application

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
echo "Checking dependencies..."
if ! python -c "import flask" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Start Flask application
echo "Starting SpritzMining on port 5023..."
echo "Access the application at: http://localhost:5023"
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
