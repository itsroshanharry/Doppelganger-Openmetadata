#!/usr/bin/env python3
"""Create metadata ingestion pipeline via API."""

import os
import requests
from dotenv import load_dotenv
import time

load_dotenv()

OM_HOST = os.getenv("OM_HOST", "http://localhost:8586/api")
OM_JWT = os.getenv("OM_JWT_TOKEN", "")


def create_ingestion_pipeline():
    """Create metadata ingestion pipeline for PostgreSQL."""
    
    headers = {"Authorization": f"Bearer {OM_JWT}"}
    
    # Get the service ID
    service_url = f"{OM_HOST}/v1/services/databaseServices/name/doppelganger_postgres"
    response = requests.get(service_url, headers=headers)
    
    if response.status_code != 200:
        print(f"✗ Failed to get service: {response.status_code}")
        return False
    
    service = response.json()
    service_id = service['id']
    print(f"✓ Found service: {service['name']} (ID: {service_id})")
    
    # Create ingestion pipeline
    pipeline_payload = {
        "name": "doppelganger_postgres_metadata",
        "displayName": "PostgreSQL Metadata Ingestion",
        "pipelineType": "metadata",
        "service": {
            "id": service_id,
            "type": "databaseService"
        },
        "sourceConfig": {
            "config": {
                "type": "DatabaseMetadata",
                "schemaFilterPattern": {
                    "includes": ["production", "sandbox"]
                },
                "includeViews": True,
                "includeTags": True,
                "markDeletedTables": True
            }
        },
        "airflowConfig": {
            "scheduleInterval": "0 0 * * *"
        }
    }
    
    pipeline_url = f"{OM_HOST}/v1/services/ingestionPipelines"
    response = requests.post(pipeline_url, json=pipeline_payload, headers=headers)
    
    if response.status_code in [200, 201]:
        pipeline = response.json()
        print(f"✓ Ingestion pipeline created: {pipeline['name']}")
        print(f"  ID: {pipeline['id']}")
        
        # Trigger the pipeline
        print("\nTriggering ingestion pipeline...")
        trigger_url = f"{OM_HOST}/v1/services/ingestionPipelines/trigger/{pipeline['id']}"
        trigger_response = requests.post(trigger_url, headers=headers)
        
        if trigger_response.status_code in [200, 201]:
            print("✓ Ingestion pipeline triggered successfully!")
            print("\nWait 1-2 minutes for ingestion to complete.")
            print("Then check: Explore → Tables in OpenMetadata UI")
            return True
        else:
            print(f"⚠ Failed to trigger pipeline: {trigger_response.status_code}")
            print(f"  Response: {trigger_response.text}")
            return False
    else:
        print(f"✗ Failed to create pipeline: {response.status_code}")
        print(f"  Response: {response.text}")
        return False


def main():
    print("Creating OpenMetadata Ingestion Pipeline...")
    print("=" * 60)
    
    if not OM_JWT or OM_JWT == "<your-jwt-from-om-settings>":
        print("\n⚠ WARNING: JWT token not configured!")
        print("Please update backend/.env with your OpenMetadata JWT token")
        return False
    
    success = create_ingestion_pipeline()
    
    if success:
        print("\n✓ Setup complete!")
        print("\nNext steps:")
        print("1. Wait 1-2 minutes for ingestion to complete")
        print("2. Go to: http://localhost:8586")
        print("3. Click 'Explore' → 'Tables'")
        print("4. You should see: production.users_financial_data")
        return True
    else:
        print("\n✗ Setup failed")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
