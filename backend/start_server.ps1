# Start Project Doppelgänger FastAPI Server
Write-Host "Starting Project Doppelgänger API Server..." -ForegroundColor Green

# Set PYTHONPATH to include backend directory
$env:PYTHONPATH = "$PSScriptRoot"

# Activate virtual environment
& "$PSScriptRoot\.venv\Scripts\Activate.ps1"

# Start the server
python -m api.main
