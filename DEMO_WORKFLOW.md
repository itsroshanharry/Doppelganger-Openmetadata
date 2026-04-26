# Demo Workflow Guide

Complete guide for running demos and testing Project Doppelgänger multiple times.

## Quick Reference

```bash
# Fresh start (before first demo)
python scripts/demo_manager.py reset
python scripts/run_ingestion.py
python scripts/tag_all_pii.py

# Run workflow
python test_e2e.py
# OR use frontend at http://localhost:4200

# Run again (keeps production, cleans sandbox)
python scripts/demo_manager.py clean-sandbox
python test_e2e.py

# Add more demo tables
python scripts/demo_manager.py create-orders
python scripts/demo_manager.py create-employees
python scripts/run_ingestion.py
python scripts/tag_all_pii.py
```

## Scenario 1: First Time Setup

Perfect for the very first demo or after major changes.

```bash
# 1. Start infrastructure
docker-compose up -d
# Wait 2-3 minutes for services to be healthy

# 2. Reset everything to clean state
cd backend
python scripts/demo_manager.py reset

# 3. Ingest metadata into OpenMetadata
python scripts/run_ingestion.py

# 4. Tag PII columns
python scripts/tag_all_pii.py

# 5. Run the workflow
python test_e2e.py

# 6. View results
python view_data.py
```

**What you get:**
- `production.users_financial_data` with 50 rows
- `sandbox.users_financial_data_synthetic` with 1000 rows
- PII tags on: `full_name`, `email`, `phone`

## Scenario 2: Run Demo Multiple Times

You want to show the demo to multiple people or test repeatedly.

```bash
# After first demo, just clean sandbox
python scripts/demo_manager.py clean-sandbox

# Run workflow again
python test_e2e.py

# View fresh results
python view_data.py
```

**Why this works:**
- Production data stays intact (no need to re-ingest)
- Sandbox is cleaned (fresh synthetic data each time)
- OpenMetadata metadata stays (no need to re-tag)
- Much faster than full reset

## Scenario 3: Add More Demo Tables

Show different types of data or more complex scenarios.

### Add Customer Orders Table

```bash
# 1. Create the table
python scripts/demo_manager.py create-orders

# 2. Ingest into OpenMetadata
python scripts/run_ingestion.py

# 3. Tag PII columns
python scripts/tag_all_pii.py

# 4. Run workflow with new table
python test_e2e.py
# OR use frontend with FQN: doppelganger_postgres.doppel_db.production.customer_orders
```

**What you get:**
- `production.customer_orders` with 75 rows
- PII columns: `customer_name`, `customer_email`, `customer_phone`, `shipping_address`

### Add Employee Records Table

```bash
# 1. Create the table
python scripts/demo_manager.py create-employees

# 2. Ingest into OpenMetadata
python scripts/run_ingestion.py

# 3. Tag PII columns
python scripts/tag_all_pii.py

# 4. Run workflow
python test_e2e.py
# OR use frontend with FQN: doppelganger_postgres.doppel_db.production.employee_records
```

**What you get:**
- `production.employee_records` with 60 rows
- PII columns: `full_name`, `email`, `phone`, `ssn`, `home_address`, `emergency_contact`, `emergency_phone`

## Scenario 4: Frontend Demo

Show the UI to stakeholders.

```bash
# 1. Ensure backend is running
cd backend
python api/main.py

# 2. Start frontend (in new terminal)
cd doppelganger-ui
ng serve

# 3. Open browser
# http://localhost:4200

# 4. Enter table FQN
doppelganger_postgres.doppel_db.production.users_financial_data

# 5. Enter email
demo@company.com

# 6. Click "Request Synthetic Clone"

# 7. View results in OpenMetadata
# Click the "View Synthetic Table" button
```

## Scenario 5: Complete Reset

Something went wrong or you want to start completely fresh.

```bash
# 1. Stop all containers
docker-compose down -v

# 2. Start fresh
docker-compose up -d
# Wait 2-3 minutes

# 3. Reset database
cd backend
python scripts/demo_manager.py reset

# 4. Setup OpenMetadata
python scripts/run_ingestion.py
python scripts/tag_all_pii.py

# 5. Test
python test_e2e.py
```

## Demo Manager Commands

### `reset`
Drops and recreates both production and sandbox schemas with fresh data.

```bash
python scripts/demo_manager.py reset
```

**Use when:**
- First time setup
- Something is broken
- Want completely fresh data

### `clean-sandbox`
Only cleans sandbox schema, keeps production intact.

```bash
python scripts/demo_manager.py clean-sandbox
```

**Use when:**
- Running demo multiple times
- Testing workflow repeatedly
- Want to regenerate synthetic data

### `create-orders`
Creates `customer_orders` table with 75 rows.

```bash
python scripts/demo_manager.py create-orders
```

**PII columns:** customer_name, customer_email, customer_phone, shipping_address

### `create-employees`
Creates `employee_records` table with 60 rows.

```bash
python scripts/demo_manager.py create-employees
```

**PII columns:** full_name, email, phone, ssn, home_address, emergency_contact, emergency_phone

### `list`
Shows all tables with row counts.

```bash
python scripts/demo_manager.py list
```

## Viewing Data

### Command Line
```bash
python view_data.py              # View production and sandbox data
python view_data.py --list       # List all tables
```

### PostgreSQL Client
```bash
docker exec -it doppelganger-postgres psql -U doppel -d doppel_db

\dt production.*
\dt sandbox.*
SELECT * FROM production.users_financial_data LIMIT 10;
SELECT * FROM sandbox.users_financial_data_synthetic LIMIT 10;
\q
```

### GUI Tool (DBeaver, pgAdmin, etc.)
```
Host:     localhost
Port:     5432
Database: doppel_db
Username: doppel
Password: doppel
```

### OpenMetadata UI
```
http://localhost:8585
Navigate to: Tables → doppelganger_postgres → doppel_db → production/sandbox
```

## Troubleshooting

### "Table not found" error
```bash
# Re-run ingestion
python scripts/run_ingestion.py
```

### "No PII tags detected"
```bash
# Re-tag columns
python scripts/tag_all_pii.py
```

### Sandbox table already exists
```bash
# Clean sandbox
python scripts/demo_manager.py clean-sandbox
```

### OpenMetadata not responding
```bash
# Check health
docker ps
docker-compose logs openmetadata

# Restart if needed
docker-compose restart openmetadata-server
```

### Connection refused to PostgreSQL
```bash
# Check if running
docker ps | grep postgres

# Restart if needed
docker-compose restart postgres
```

## Best Practices for Demos

### Before Demo
1. Run full reset: `python scripts/demo_manager.py reset`
2. Verify services: `docker ps` (all should be healthy)
3. Test workflow once: `python test_e2e.py`
4. Open OpenMetadata: `http://localhost:8585`
5. Have frontend ready: `ng serve` in doppelganger-ui

### During Demo
1. Show OpenMetadata UI first (explain governance)
2. Point out PII tags on production table
3. Run workflow via frontend (visual impact)
4. Show loading state (explain what's happening)
5. Click "View Synthetic Table" (show lineage)
6. Compare data in `view_data.py` (show statistics match)

### After Demo
1. Clean sandbox: `python scripts/demo_manager.py clean-sandbox`
2. Ready for next demo immediately

### For Multiple Demos in One Day
- Use `clean-sandbox` between demos (fast)
- Don't use `reset` unless something breaks
- Keep production data consistent for comparison

## Time Estimates

| Operation | Time | Notes |
|-----------|------|-------|
| `docker-compose up -d` | 2-3 min | First time only |
| `demo_manager.py reset` | 5 sec | Fast |
| `run_ingestion.py` | 30-60 sec | Depends on tables |
| `tag_all_pii.py` | 5-10 sec | Fast |
| `test_e2e.py` | 10-15 sec | Includes synthesis |
| `clean-sandbox` | 2 sec | Very fast |
| Full reset workflow | 2-3 min | Including ingestion |
| Quick re-run | 15 sec | Just clean + run |

## Summary

**For first demo:**
```bash
reset → ingest → tag → run
```

**For repeated demos:**
```bash
clean-sandbox → run
```

**For more variety:**
```bash
create-orders → ingest → tag → run
```

**When things break:**
```bash
docker-compose down -v → up -d → reset → ingest → tag → run
```

---

**Pro Tip:** Keep a terminal window open with `python view_data.py` ready to show the data comparison immediately after the workflow completes!
