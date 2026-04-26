#!/bin/bash
# Start Project Doppelgänger FastAPI Server

echo "Starting Project Doppelgänger API Server..."

# Set PYTHONPATH to include backend directory
export PYTHONPATH="$(dirname "$0")"

# Activate virtual environment
source "$(dirname "$0")/.venv/Scripts/activate"

# Start the server
python -m api.main
