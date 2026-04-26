#!/usr/bin/env python3
"""
Run this ONCE before using Doppelgänger to register the sandbox hierarchy in OpenMetadata.

This script creates:
1. sandbox_service (PostgreSQL database service)
2. sandbox_db (database within the service)
3. sandbox schema (schema within the database)

Usage:
    cd backend
    source .venv/bin/activate
    python scripts/om_setup.py
"""

import os
import sys
from dotenv import load_dotenv

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

load_dotenv()

from agents import get_om_client
from metadata.generated.schema.api.services.createDatabaseService import CreateDatabaseServiceRequest
from metadata.generated.schema.api.data.createDatabase import CreateDatabaseRequest
from metadata.generated.schema.api.data.createDatabaseSchema import CreateDatabaseSchemaRequest
from metadata.generated.schema.entity.services.databaseService import (
    DatabaseConnection,
    DatabaseServiceType,
)
from metadata.generated.schema.entity.services.connections.database.postgresConnection import (
    PostgresConnection,
)
from metadata.generated.schema.entity.services.connections.database.common.basicAuth import BasicAuth


def get_value(obj):
    """Extract value from Pydantic model (v1 or v2 compatible)"""
    if obj is None:
        return ""
    if hasattr(obj, 'root'):
        return str(obj.root)
    if hasattr(obj, '__root__'):
        return str(obj.__root__)
    return str(obj)


def main():
    print("=" * 60)
    print("OpenMetadata Sandbox Setup")
    print("=" * 60)
    print()
    
    try:
        client = get_om_client()
        print("✓ Connected to OpenMetadata")
        print()
        
        # 1. Create or get sandbox DB service
        print("Step 1: Creating sandbox database service...")
        try:
            svc_request = CreateDatabaseServiceRequest(
                name="sandbox_service",
                serviceType=DatabaseServiceType.Postgres,
                connection=DatabaseConnection(
                    config=PostgresConnection(
                        username="doppel",
                        authType=BasicAuth(password="doppel"),
                        hostPort="localhost:5432",
                        database="doppel_db",
                    )
                ),
            )
            svc = client.create_or_update(svc_request)
            svc_fqn = get_value(svc.fullyQualifiedName)
            print(f"  ✓ Service: {svc_fqn}")
        except Exception as e:
            print(f"  ⚠ Service may already exist: {e}")
            svc_fqn = "sandbox_service"
        
        print()
        
        # 2. Create or get database within service
        print("Step 2: Creating sandbox database...")
        try:
            db_request = CreateDatabaseRequest(
                name="sandbox_db",
                service=svc_fqn,
            )
            db = client.create_or_update(db_request)
            db_fqn = get_value(db.fullyQualifiedName)
            print(f"  ✓ Database: {db_fqn}")
        except Exception as e:
            print(f"  ⚠ Database may already exist: {e}")
            db_fqn = f"{svc_fqn}.sandbox_db"
        
        print()
        
        # 3. Create or get schema within database
        print("Step 3: Creating sandbox schema...")
        try:
            schema_request = CreateDatabaseSchemaRequest(
                name="sandbox",
                database=db_fqn,
            )
            schema = client.create_or_update(schema_request)
            schema_fqn = get_value(schema.fullyQualifiedName)
            print(f"  ✓ Schema: {schema_fqn}")
        except Exception as e:
            print(f"  ⚠ Schema may already exist: {e}")
            schema_fqn = f"{db_fqn}.sandbox"
        
        print()
        print("=" * 60)
        print("✓ Setup Complete!")
        print("=" * 60)
        print()
        print(f"Sandbox Schema FQN: {schema_fqn}")
        print()
        print("Add this to your backend/.env file:")
        print(f"OM_SANDBOX_SCHEMA_FQN={schema_fqn}")
        print()
        
    except Exception as e:
        print(f"✗ Setup failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
