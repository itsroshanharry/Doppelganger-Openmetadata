# Quick Start Guide - Project Doppelgänger

Get up and running in 5 minutes!

## 🚀 Fast Track Setup

### 1. Start Services (1 minute)

```bash
docker-compose up -d
```

### 2. Get OpenMetadata JWT Token (1 minute)

1. Open: http://localhost:8585
2. Login: `admin` / `admin`
3. Go to: Settings → Bots → ingestion-bot
4. Copy JWT token

### 3. Configure Environment (30 seconds)

Edit `backend/.env`:
```dotenv
OM_JWT_TOKEN=<paste-token-here>
ANTHROPIC_API_KEY=<your-key>
```

### 4. Install & Test (2 minutes)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

### 5. Run API (30 seconds)

```bash
# Windows PowerShell
cd backend
.\start_server.ps1

# Or manually set PYTHONPATH
$env:PYTHONPATH = "$PWD"
python -m api.main
```

Visit: http://localhost:8000

## 🎯 Test the System

```bash
curl -X POST http://localhost:8000/synthesize \
  -H "Content-Type: application/json" \
  -d '{
    "table_fqn": "prod_service.production.public.users_financial_data",
    "user_request": "Generate synthetic data"
  }'
```

## 📁 Project Structure

```
doppelganger/
├── backend/
│   ├── agents/              # 4 specialized agents
│   │   ├── governance_agent.py    # Detects PII tags
│   │   ├── synthesis_agent.py     # Generates synthetic data
│   │   ├── writeback_agent.py     # Writes to DB + OpenMetadata
│   │   └── lineage_agent.py       # Draws lineage edges
│   ├── graph/               # LangGraph orchestration
│   │   ├── state.py              # Workflow state schema
│   │   └── workflow.py           # Agent coordination
│   ├── api/                 # FastAPI REST endpoints
│   │   └── main.py
│   ├── tests/               # Pytest test suite
│   └── sql/                 # Database seed scripts
├── docker-compose.yml       # PostgreSQL + OpenMetadata
└── README.md
```

## 🧪 Run Tests

```bash
# All tests
pytest

# Specific agent
pytest backend/tests/test_governance_agent.py -v

# With coverage
pytest --cov=backend
```

## 🔧 Key Components

### Agents

1. **GovernanceAgent**: Reads OpenMetadata, detects PII tags
2. **SynthesisAgent**: Uses SDV to generate synthetic data
3. **WriteBackAgent**: Writes to sandbox schema, registers in OM
4. **LineageAgent**: Creates lineage from source → synthetic

### Workflow (LangGraph)

```
User Request → Governance Check → [Has PII?]
                                    ↓ Yes
                              Synthesis → Write-Back → Lineage → Done
                                    ↓ No
                                  Done (no synthesis needed)
```

### API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check
- `POST /synthesize` - Main synthesis endpoint

## 📊 Database Schema

### Production Schema
- `production.users_financial_data` (50 rows with PII)

### Sandbox Schema
- `sandbox.users_financial_data_synthetic` (created by agent)

## 🎨 Frontend (Optional)

```bash
npm install -g @angular/cli@18
ng new doppelganger-ui --routing --style=scss --standalone
cd doppelganger-ui
ng serve
```

## 🐛 Common Issues

### Port Already in Use
```bash
# Check what's using port 5432 or 8585
netstat -an | grep 5432
```

### OpenMetadata Not Starting
```bash
docker-compose logs openmetadata
docker-compose restart openmetadata
```

### Python Import Errors
```bash
# Ensure venv is activated
which python  # Should show .venv path
pip install -r requirements.txt --force-reinstall
```

## 📚 Next Steps

1. ✅ Tag tables in OpenMetadata with `PII.Sensitive`
2. ✅ Test synthesis workflow
3. ✅ View lineage in OpenMetadata UI
4. ✅ Build Angular frontend
5. ✅ Add authentication

## 🎓 Learn More

- See `SETUP.md` for detailed setup instructions
- See `README.md` for architecture overview
- See blueprint files for implementation details

## 💡 Pro Tips

- Use `pytest -x` to stop on first failure
- Check OpenMetadata UI for lineage visualization
- Limit synthesis to 1000 rows for demo speed
- Use SDV's `evaluate()` method to show quality scores

## 🏆 Demo Script

1. Show production table with PII in OpenMetadata
2. Make API call to `/synthesize`
3. Show synthetic table created in sandbox
4. Show lineage edge in OpenMetadata UI
5. Compare real vs synthetic data quality

---

**Ready to build?** Start with `docker-compose up -d` and follow the steps above!
