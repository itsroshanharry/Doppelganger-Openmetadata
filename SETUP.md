# Project Doppelgänger - Setup Guide

## Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Node.js 18+ (for Angular frontend)
- Git

## Step-by-Step Setup

### 1. Clone and Navigate

```bash
cd doppelganger
```

### 2. Start Infrastructure

```bash
docker-compose up -d
```

Wait for services to start (about 30-60 seconds). Verify:
- PostgreSQL: `docker ps | grep postgres`
- OpenMetadata: `docker ps | grep openmetadata`

### 3. Access OpenMetadata

1. Open browser: `http://localhost:8585`
2. Default credentials: `admin / admin`
3. Navigate to: Settings → Bots → ingestion-bot
4. Copy the JWT token

### 4. Configure Backend

Edit `backend/.env`:

```dotenv
OM_HOST=http://localhost:8585/api
OM_JWT_TOKEN=<paste-your-jwt-token-here>
POSTGRES_CONN=postgresql+psycopg2://doppel:doppel@localhost:5432/doppel_db
ANTHROPIC_API_KEY=<your-anthropic-key>
```

### 5. Install Python Dependencies

```bash
cd backend
python -m venv .venv

# On Windows
.venv\Scripts\activate

# On Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

### 6. Verify Database Setup

```bash
# Connect to PostgreSQL
docker exec -it <postgres-container-id> psql -U doppel -d doppel_db

# Check schemas
\dn

# Check production table
SELECT COUNT(*) FROM production.users_financial_data;

# Should return 50 rows
\q
```

### 7. Run Tests

```bash
# From project root
pytest

# Or with verbose output
pytest -v
```

### 8. Start Backend API

```bash
cd backend
python api/main.py
```

API will be available at: `http://localhost:8000`

Test health endpoint:
```bash
curl http://localhost:8000/health
```

### 9. Test the Synthesis Endpoint

```bash
curl -X POST http://localhost:8000/synthesize \
  -H "Content-Type: application/json" \
  -d '{
    "table_fqn": "prod_service.production.public.users_financial_data",
    "user_request": "I need synthetic data for ML training"
  }'
```

### 10. Setup Angular Frontend (Optional)

```bash
# Install Angular CLI globally
npm install -g @angular/cli@18

# Create new Angular project
ng new doppelganger-ui --routing --style=scss --standalone

cd doppelganger-ui

# Add Angular Material
ng add @angular/material

# Start development server
ng serve
```

Frontend will be available at: `http://localhost:4200`

## Troubleshooting

### OpenMetadata Not Starting

```bash
# Check logs
docker-compose logs openmetadata

# Restart services
docker-compose down
docker-compose up -d
```

### PostgreSQL Connection Issues

```bash
# Check if port 5432 is available
netstat -an | grep 5432

# Verify credentials
docker exec -it <postgres-container> psql -U doppel -d doppel_db
```

### Python Import Errors

```bash
# Ensure virtual environment is activated
which python  # Should point to .venv/bin/python

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### SDV Installation Issues

SDV requires numpy and pandas. If you encounter issues:

```bash
pip install numpy==1.26.4 pandas==2.2.3
pip install sdv==1.17.2
```

## Next Steps

1. Tag the production table in OpenMetadata with `PII.Sensitive`
2. Test the synthesis workflow
3. Check lineage in OpenMetadata UI
4. Build the Angular frontend components
5. Add authentication and authorization

## Development Workflow

1. Write tests first (TDD approach)
2. Run tests: `pytest -x` (stop on first failure)
3. Implement feature
4. Verify tests pass
5. Commit changes

## Useful Commands

```bash
# Run specific test file
pytest backend/tests/test_governance_agent.py -v

# Run with coverage
pytest --cov=backend --cov-report=html

# Format code
black backend/

# Lint code
flake8 backend/

# Type checking
mypy backend/
```
