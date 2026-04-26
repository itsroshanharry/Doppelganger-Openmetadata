#!/usr/bin/env python3
"""
Tag PII columns for all demo tables in OpenMetadata using REST API.

This script tags PII columns for:
- users_financial_data
- customer_orders (if exists)
- employee_records (if exists)
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

OM_HOST = os.getenv("OM_HOST", "http://localhost:8585/api")
OM_JWT = os.getenv("OM_JWT_TOKEN", "")
HEADERS = {
    "Authorization": f"Bearer {OM_JWT}",
    "Content-Type": "application/json"
}

# Table configurations with their PII columns
TABLES_CONFIG = {
    "users_financial_data": {
        "fqn": "doppelganger_postgres.doppel_db.production.users_financial_data",
        "pii_columns": {
            "full_name": "PII.Sensitive",
            "email": "PII.Sensitive",
            "phone": "PII.Sensitive"
        }
    },
    "customer_orders": {
        "fqn": "doppelganger_postgres.doppel_db.production.customer_orders",
        "pii_columns": {
            "customer_name": "PII.Sensitive",
            "customer_email": "PII.Sensitive",
            "customer_phone": "PII.Sensitive",
            "shipping_address": "PII.Sensitive"
        }
    },
    "employee_records": {
        "fqn": "doppelganger_postgres.doppel_db.production.employee_records",
        "pii_columns": {
            "full_name": "PII.Sensitive",
            "email": "PII.Sensitive",
            "phone": "PII.Sensitive",
            "ssn": "PII.Sensitive",
            "home_address": "PII.Sensitive",
            "emergency_contact": "PII.Sensitive",
            "emergency_phone": "PII.Sensitive"
        }
    },
    "patient_records": {
        "fqn": "doppelganger_postgres.doppel_db.production.patient_records",
        "pii_columns": {
            "full_name": "PII.Sensitive",
            "date_of_birth": "PII.Sensitive",
            "ssn": "PII.Sensitive",
            "email": "PII.Sensitive",
            "phone": "PII.Sensitive",
            "home_address": "PII.Sensitive",
            "insurance_id": "PII.Sensitive",
            "diagnosis": "PII.Sensitive",
            "medication": "PII.Sensitive",
            "primary_physician": "PII.Sensitive",
            "emergency_contact_name": "PII.Sensitive",
            "emergency_contact_phone": "PII.Sensitive"
        }
    }
}


def ensure_classification_exists(name: str, description: str):
    """Create a classification tag category if it doesn't already exist."""
    url = f"{OM_HOST}/v1/classifications"
    check = requests.get(f"{url}/name/{name}", headers=HEADERS)
    if check.status_code == 200:
        print(f"  ✓ Classification '{name}' already exists")
        return True
    
    resp = requests.post(url, json={"name": name, "description": description}, headers=HEADERS)
    if resp.status_code in [200, 201]:
        print(f"  ✓ Created classification: {name}")
        return True
    else:
        print(f"  ✗ Failed to create classification {name}: {resp.text}")
        return False


def ensure_tag_exists(classification: str, tag_name: str):
    """Create a tag within a classification if it doesn't exist."""
    url = f"{OM_HOST}/v1/tags"
    check = requests.get(f"{url}/name/{classification}.{tag_name}", headers=HEADERS)
    if check.status_code == 200:
        print(f"  ✓ Tag '{classification}.{tag_name}' already exists")
        return True
    
    resp = requests.post(url, json={
        "name": tag_name,
        "classification": classification,
        "description": f"{tag_name} data classification"
    }, headers=HEADERS)
    if resp.status_code in [200, 201]:
        print(f"  ✓ Created tag: {classification}.{tag_name}")
        return True
    else:
        print(f"  ✗ Failed to create tag: {resp.text}")
        return False


def tag_table_columns(table_name: str, table_fqn: str, column_tags: dict):
    """Tag PII columns for a specific table."""
    print(f"\n📋 Processing {table_name}...")
    
    # 1. Fetch the table
    url = f"{OM_HOST}/v1/tables/name/{table_fqn}?fields=columns,tags"
    resp = requests.get(url, headers=HEADERS)
    
    if resp.status_code != 200:
        print(f"  ✗ Table not found: {table_fqn}")
        return False
    
    table = resp.json()
    table_id = table["id"]
    columns = table.get("columns", [])
    
    print(f"  ✓ Found table with {len(columns)} columns")
    
    # 2. Tag individual columns
    patch_url = f"{OM_HOST}/v1/tables/{table_id}"
    patch_headers = {**HEADERS, "Content-Type": "application/json-patch+json"}
    
    tagged_count = 0
    for col_name, tag_fqn in column_tags.items():
        col_index = next(
            (i for i, c in enumerate(columns) if c.get("name") == col_name), None
        )
        
        if col_index is None:
            print(f"    ⚠ Column '{col_name}' not found")
            continue
        
        # Check if already tagged
        existing_tags = columns[col_index].get("tags", [])
        already_tagged = any(
            tag.get("tagFQN") == tag_fqn for tag in existing_tags
        )
        
        if already_tagged:
            print(f"    - Already tagged: {col_name}")
            continue
        
        # Add tag
        col_patch = [
            {
                "op": "add",
                "path": f"/columns/{col_index}/tags/0",
                "value": {
                    "tagFQN": tag_fqn,
                    "source": "Classification",
                    "labelType": "Manual",
                    "state": "Confirmed"
                }
            }
        ]
        
        resp = requests.patch(patch_url, json=col_patch, headers=patch_headers)
        if resp.status_code in [200, 201]:
            print(f"    ✓ Tagged column: {col_name}")
            tagged_count += 1
        else:
            print(f"    ✗ Failed to tag {col_name}: {resp.status_code}")
    
    if tagged_count > 0:
        print(f"  ✓ Tagged {tagged_count} new columns")
    else:
        print(f"  - No new tags needed")
    
    return True


def main():
    """Main function."""
    print("=" * 80)
    print("🏷️  PII Tagging Script for All Demo Tables")
    print("=" * 80)
    
    # Ensure PII classification and tags exist
    print("\n🔧 Setting up PII classification...")
    if not ensure_classification_exists("PII", "Personally Identifiable Information"):
        print("\n❌ Failed to ensure PII classification exists. Exiting.")
        return
    
    if not ensure_tag_exists("PII", "Sensitive"):
        print("\n❌ Failed to ensure PII.Sensitive tag exists. Exiting.")
        return
    
    # Process each table
    print("\n📊 Tagging tables...")
    success_count = 0
    for table_name, config in TABLES_CONFIG.items():
        if tag_table_columns(table_name, config["fqn"], config["pii_columns"]):
            success_count += 1
    
    # Summary
    print("\n" + "=" * 80)
    print(f"✅ Completed! Tagged {success_count}/{len(TABLES_CONFIG)} tables")
    print("=" * 80)
    
    if success_count < len(TABLES_CONFIG):
        print("\n⚠️  Some tables were not found. Make sure to:")
        print("  1. Create the tables: python scripts/demo_manager.py create-orders")
        print("  2. Run ingestion: python scripts/run_ingestion.py")
        print("  3. Then run this script again")
    
    print(f"\n🌐 View in OpenMetadata: {OM_HOST.replace('/api', '')}")


if __name__ == "__main__":
    main()
