# Frontend Quick Start Guide

## Prerequisites
- Node.js 18+ installed
- Angular CLI 18 installed globally: `npm install -g @angular/cli@18`
- Backend running on `http://localhost:8000`

## Installation

```bash
cd doppelganger-ui
npm install
```

## Development Server

```bash
ng serve
```

Navigate to `http://localhost:4200/` in your browser.

## Usage

1. Enter the table FQN (Fully Qualified Name):
   - Example: `doppelganger_postgres.doppel_db.production.users_financial_data`
   - Format: `serviceName.databaseName.schemaName.tableName`

2. Enter your email for audit logging:
   - Example: `developer@company.com`

3. Click "Request Synthetic Clone"

4. The system will:
   - Detect PII tags in the source table
   - Generate synthetic data (1000 rows from 50 real rows)
   - Write to sandbox schema in PostgreSQL
   - Register the table in OpenMetadata
   - Create lineage edge between source and synthetic tables

5. View the result:
   - Click "View Synthetic Table" to open OpenMetadata
   - See PII tags that were detected
   - Access the sandbox table FQN

## API Endpoint

The frontend connects to:
- `POST http://localhost:8000/api/clone`

Request body:
```json
{
  "table_fqn": "doppelganger_postgres.doppel_db.production.users_financial_data",
  "user_email": "developer@company.com"
}
```

Response:
```json
{
  "status": "success",
  "om_url": "http://localhost:8585/table/...",
  "sandbox_table_fqn": "sandbox.users_financial_data_synthetic",
  "has_pii": true,
  "pii_tags": ["PII.Sensitive"],
  "error": ""
}
```

## Build for Production

```bash
ng build
```

Build artifacts will be stored in the `dist/` directory.

## Troubleshooting

### CORS Issues
- Ensure backend is running with CORS enabled for `http://localhost:4200`
- Check `backend/api/main.py` for CORS configuration

### Connection Refused
- Verify backend is running: `curl http://localhost:8000/health`
- Check that Docker containers are up: `docker ps`

### Module Not Found
- Run `npm install` in the `doppelganger-ui` directory
- Clear cache: `npm cache clean --force`
