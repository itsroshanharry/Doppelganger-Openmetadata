#!/usr/bin/env python3
"""Setup script to register PostgreSQL database in OpenMetadata via REST API."""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

OM_HOST = os.getenv("OM_HOST", "http://localhost:8586/api")
OM_JWT = os.getenv("OM_JWT_TOKEN", "")


def create_postgres_service():
    """Register PostgreSQL service in OpenMetadata via REST API."""
    
    service_name = "doppelganger_postgres"
    
    print(f"Creating database service: {service_name}")
    
    # Check if service exists
    headers = {"Authorization": f"Bearer {OM_JWT}"}
    check_url = f"{OM_HOST}/v1/services/databaseServices/name/{service_name}"
    
    response = requests.get(check_url, headers=headers)
    if response.status_code == 200:
        print(f"Service exists, using existing service...")
        return response.json()
    
    # Create new service with Docker network hostname
    service_payload = {
        "name": service_name,
        "serviceType": "Postgres",
        "connection": {
            "config": {
                "type": "Postgres",
                "username": "doppel",
                "authType": {
                    "password": "doppel"
                },
                "hostPort": "doppelganger-postgres:5432",  # Use full Docker container name
                "database": "doppel_db",
                "sslMode": "disable"
            }
        }
    }
    
    create_url = f"{OM_HOST}/v1/services/databaseServices"
    response = requests.post(create_url, json=service_payload, headers=headers)
    
    if response.status_code in [200, 201]:
        service = response.json()
        print(f"✓ Service created: {service['name']}")
        print(f"  ID: {service['id']}")
        print(f"  Host: postgres:5432 (Docker network)")
        return service
    else:
        print(f"✗ Failed to create service: {response.status_code}")
        print(f"  Response: {response.text}")
        return None


def main():
    print("Setting up OpenMetadata with PostgreSQL database...")
    print("=" * 60)
    
    if not OM_JWT or OM_JWT == "<your-jwt-from-om-settings>":
        print("\n⚠ WARNING: JWT token not configured!")
        print("Please update backend/.env with your OpenMetadata JWT token")
        print("\nTo get the token:")
        print("1. Go to http://localhost:8586")
        print("2. Login (admin/admin)")
        print("3. Settings → Bots → ingestion-bot")
        print("4. Copy the JWT token")
        print("\nSkipping service creation for now...")
        return False
    
    service = create_postgres_service()
    
    if service:
        print("\n✓ Setup complete!")
        print("\nNext steps:")
        print("1. Go to OpenMetadata UI: http://localhost:8586")
        print("2. Navigate to Settings → Services → Databases")
        print(f"3. Find '{service['name']}' and test connection")
        print("4. Run metadata ingestion to discover tables")
        return True
    else:
        print("\n✗ Setup failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
