#!/usr/bin/env python3
"""
Runs PostgreSQL metadata ingestion directly via the Python SDK.
No Airflow, no UI, no pipelines — just Python.
Run this once to populate OpenMetadata with your tables.

Usage:
    cd backend
    source .venv/bin/activate  # Windows: .venv\Scripts\activate
    python scripts/run_ingestion.py
"""

import os
from dotenv import load_dotenv
from metadata.workflow.metadata import MetadataWorkflow

load_dotenv()

OM_HOST = os.getenv("OM_HOST", "http://localhost:8585/api")
OM_JWT  = os.getenv("OM_JWT_TOKEN", "")

INGESTION_CONFIG = {
    "source": {
        "type": "postgres",
        "serviceName": "doppelganger_postgres",
        "serviceConnection": {
            "config": {
                "type": "Postgres",
                "username": "doppel",
                "authType": {
                    "password": "doppel"
                },
                # IMPORTANT: Use localhost here because this Python script
                # runs on your host machine, not inside Docker
                "hostPort": "localhost:5432",
                "database": "doppel_db",
                "sslMode": "disable"
            }
        },
        "sourceConfig": {
            "config": {
                "type": "DatabaseMetadata",
                "schemaFilterPattern": {
                    "includes": ["production", "sandbox"]
                },
                "tableFilterPattern": {
                    "includes": [".*"]
                },
                "includeViews": True,
                "includeTags": True,
                "markDeletedTables": False
            }
        }
    },
    "sink": {
        "type": "metadata-rest",
        "config": {}
    },
    "workflowConfig": {
        "loggerLevel": "INFO",
        "openMetadataServerConfig": {
            "hostPort": OM_HOST,
            "authProvider": "openmetadata",
            "securityConfig": {
                "jwtToken": OM_JWT
            }
        }
    }
}

if __name__ == "__main__":
    print("Starting PostgreSQL metadata ingestion...")
    print(f"  Source: localhost:5432/doppel_db")
    print(f"  Target: {OM_HOST}")
    print(f"  Schemas: production, sandbox")
    print()

    workflow = MetadataWorkflow.create(INGESTION_CONFIG)
    workflow.execute()
    workflow.raise_from_status()
    workflow.print_status()
    workflow.stop()

    print()
    print("✓ Ingestion complete!")
    print(f"  View tables at: {OM_HOST.replace('/api', '')}/explore/tables")
