# Project Doppelgänger - Demo Guide

## Quick Demo (3 Minutes)

### Prerequisites
- Docker containers running
- Backend API started
- OpenMetadata accessible

### Demo Script

#### 1. Show the Problem (30 seconds)
```bash
# Show production table with PII
curl http://localhost:8585/api/v1/tables/name/doppelganger_postgres.doppel_db.production.users_financial_data
```

Point out:
- Real email addresses
- Real phone numbers
- PII.Sensitive tags

#### 2. Request Synthetic Clone (30 seconds)
```bash
curl -X POST http://localhost:8000/api/clone \
  -H "Content-Type: application/json" \
  -d '{
    "table_fqn": "doppelganger_postgres.doppel_db.production.users_financial_data",
    "user_email": "demo@company.com"
  }'
```

Watch the workflow execute:
- Governance Agent detects PII
- Synthesis Agent generates 1000 rows
- Writeback Agent creates sandbox table
- Lineage Agent links tables

#### 3. Show Results (1 minute)
Open the returned OpenMetadata URL in browser:
```
http://localhost:8585/table/doppelganger_postgres.doppel_db.sandbox.users_financial_data_synthetic
```

Show:
- ✅ Same schema as production
- ✅ 1000 synthetic rows
- ✅ Fake emails (no real PII)
- ✅ Statistically similar data
- ✅ "Synthetic clone" description

#### 4. Show Lineage (1 minute)
Click "Lineage" tab in OpenMetadata UI

Visual graph shows:
```
[production.users_financial_data] ──→ [sandbox.users_financial_data_synthetic]
```

#### 5. Compare Data (30 seconds)
```bash
# Real data
docker exec doppelganger-postgres psql -U doppel -d doppel_db \
  -c "SELECT email, phone FROM production.users_financial_data LIMIT 3;"

# Synthetic data
docker exec doppelganger-postgres psql -U doppel -d doppel_db \
  -c "SELECT email, phone FROM sandbox.users_financial_data_synthetic LIMIT 3;"
```

Point out:
- Real: `user1@acme.com`, `+91-9000000001`
- Synthetic: `fake-email-xyz@example.com`, `+1-555-0123`

---

## Full Demo (10 Minutes)

### Part 1: Architecture Overview (2 minutes)

Show diagram:
```
┌─────────────┐
│   FastAPI   │
│   Backend   │
└──────┬──────┘
       │
       v
┌─────────────────────────────────────┐
│        LangGraph Workflow           │
├─────────────────────────────────────┤
│  1. Governance Agent                │
│     ↓ (detects PII tags)            │
│  2. Synthesis Agent                 │
│     ↓ (generates synthetic data)    │
│  3. Writeback Agent                 │
│     ↓ (saves to sandbox)            │
│  4. Lineage Agent                   │
│     ↓ (tracks in OpenMetadata)      │
└─────────────────────────────────────┘
       │
       v
┌──────────────┬──────────────┐
│  PostgreSQL  │ OpenMetadata │
│   Sandbox    │   Catalog    │
└──────────────┴──────────────┘
```

### Part 2: Live Workflow (5 minutes)

#### Step 1: Check Production Table
```bash
# Show table in OpenMetadata
open http://localhost:8585/table/doppelganger_postgres.doppel_db.production.users_financial_data

# Show PII tags
# Show real data sample
```

#### Step 2: Run End-to-End Test
```bash
cd backend
python test_e2e.py
```

Watch console output:
```
Building workflow graph...
✓ Graph built successfully

Executing workflow...
------------------------------------------------------------
[Governance Node] Analyzing table...
[Governance Node] PII detected: PII.Sensitive
[Synthesis Node] Loading 50 real rows...
[Synthesis Node] Generating 1000 synthetic rows...
[Writeback Node] Writing to sandbox.users_financial_data_synthetic...
[Writeback Node] Registering in OpenMetadata...
[Lineage Node] Creating lineage edge...

============================================================
WORKFLOW COMPLETED SUCCESSFULLY
============================================================

Source Table:     doppelganger_postgres.doppel_db.production.users_financial_data
Has PII:          True
PII Tags:         PII.Sensitive
Columns:          9 columns
Sandbox Table:    doppelganger_postgres.doppel_db.sandbox.users_financial_data_synthetic
OpenMetadata URL: http://localhost:8585/table/...
Synthetic Rows:   1000 rows generated

✓ Test passed!
```

#### Step 3: Verify in OpenMetadata
- Open the URL from test output
- Show table schema
- Show sample data
- Show lineage graph

#### Step 4: Query Synthetic Data
```bash
docker exec doppelganger-postgres psql -U doppel -d doppel_db \
  -c "SELECT * FROM sandbox.users_financial_data_synthetic LIMIT 10;"
```

### Part 3: Technical Deep Dive (3 minutes)

#### Show Agent Code
```bash
# Governance Agent
cat backend/agents/governance_agent.py | head -50

# Synthesis Agent
cat backend/agents/synthesis_agent.py | head -50
```

#### Show LangGraph Workflow
```bash
cat backend/graph/workflow.py | grep "def.*_node"
```

#### Show API Endpoint
```bash
cat backend/api/main.py | grep -A 20 "def clone_table"
```

---

## Key Talking Points

### 1. Autonomous Operation
"No human intervention needed. The system detects PII, generates synthetic data, and tracks lineage automatically."

### 2. Privacy-Safe
"Synthetic data is statistically similar but contains zero real PII. Safe for development, testing, and ML training."

### 3. Governance Integration
"Fully integrated with OpenMetadata for governance tags, lineage tracking, and data catalog."

### 4. Multi-Agent Architecture
"Four specialized agents orchestrated by LangGraph for complex workflow automation."

### 5. Production-Ready
"Built with FastAPI, PostgreSQL, and enterprise-grade tools. Ready for real-world deployment."

---

## Common Questions & Answers

**Q: How long does it take to generate synthetic data?**
A: ~10-30 seconds for 1000 rows, depending on table complexity.

**Q: How accurate is the synthetic data?**
A: SDV maintains statistical properties (distributions, correlations) while ensuring zero PII leakage.

**Q: Can it handle large tables?**
A: Yes, but we sample 1000 rows for training to keep generation fast. Configurable.

**Q: What if a table has no PII?**
A: Workflow short-circuits and returns the original table URL directly.

**Q: Does it work with other databases?**
A: Currently PostgreSQL, but architecture supports any database with OpenMetadata connector.

**Q: How does lineage tracking work?**
A: Lineage Agent creates edges in OpenMetadata's lineage graph, visible in the UI.

---

## Troubleshooting During Demo

### If API returns error:
```bash
# Check logs
docker logs doppelganger-openmetadata
docker logs doppelganger-postgres

# Restart services
docker-compose restart
```

### If OpenMetadata is slow:
"OpenMetadata is loading... this is normal for the first request after startup."

### If synthetic data looks wrong:
"SDV learns from real data distributions. With only 50 training rows, some variation is expected. Production would use more data."

---

## Post-Demo Resources

- GitHub: [Link to repository]
- Documentation: `README.md`, `SETUP.md`, `QUICKSTART.md`
- Technical Details: `SOLUTION_IMPLEMENTED.md`
- Status: `COMPLETION_STATUS.md`

---

**Demo Duration**: 3-10 minutes depending on depth
**Audience**: Technical (developers, data engineers, architects)
**Prerequisites**: Docker, basic SQL knowledge
**Wow Factor**: ⭐⭐⭐⭐⭐ (Autonomous AI + Privacy + Governance)
