#!/usr/bin/env python3
"""
Tags PII columns on the users_financial_data table in OpenMetadata.
Run this once after run_ingestion.py succeeds.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

OM_HOST = os.getenv("OM_HOST", "http://localhost:8585/api")
OM_JWT  = os.getenv("OM_JWT_TOKEN", "")
HEADERS = {
    "Authorization": f"Bearer {OM_JWT}",
    "Content-Type": "application/json"
}

# The FQN pattern is: serviceName.databaseName.schemaName.tableName
TABLE_FQN = "doppelganger_postgres.doppel_db.production.users_financial_data"

# Columns to tag and their PII type
PII_COLUMNS = {
    "email":        "PII.Sensitive",
    "phone":        "PII.Sensitive",
    "ssn":          "PII.Sensitive",
    "credit_card":  "PII.Sensitive",
    "full_name":    "PII.NonSensitive",
}

def ensure_classification_exists(name: str, description: str):
    """Create a classification tag category if it doesn't already exist."""
    url = f"{OM_HOST}/v1/classifications"
    check = requests.get(f"{url}/name/{name}", headers=HEADERS)
    if check.status_code == 200:
        print(f"  Classification '{name}' already exists")
        return
    resp = requests.post(url, json={"name": name, "description": description}, headers=HEADERS)
    if resp.status_code in [200, 201]:
        print(f"  ✓ Created classification: {name}")
    else:
        print(f"  ✗ Failed to create classification {name}: {resp.text}")


def ensure_tag_exists(classification: str, tag_name: str):
    """Create a tag within a classification if it doesn't exist."""
    url = f"{OM_HOST}/v1/tags"
    check = requests.get(f"{url}/name/{classification}.{tag_name}", headers=HEADERS)
    if check.status_code == 200:
        print(f"  Tag '{classification}.{tag_name}' already exists")
        return
    resp = requests.post(url, json={
        "name": tag_name,
        "classification": classification,
        "description": f"{tag_name} data classification"
    }, headers=HEADERS)
    if resp.status_code in [200, 201]:
        print(f"  ✓ Created tag: {classification}.{tag_name}")
    else:
        print(f"  ✗ Failed to create tag: {resp.text}")


def tag_table_pii(table_fqn: str, column_tags: dict):
    """Apply PII tags to specific columns using JSON Patch."""

    # 1. Fetch the table to get its ID
    url = f"{OM_HOST}/v1/tables/name/{table_fqn}?fields=columns,tags"
    resp = requests.get(url, headers=HEADERS)
    if resp.status_code != 200:
        print(f"✗ Table not found: {table_fqn}")
        print(f"  Response: {resp.text}")
        return

    table = resp.json()
    table_id = table["id"]
    columns = table.get("columns", [])

    print(f"\nTagging table: {table_fqn}")
    print(f"  Table ID: {table_id}")

    # 2. Build JSON Patch to add PII tag to the table itself
    table_patch = [
        {
            "op": "add",
            "path": "/tags/0",
            "value": {
                "tagFQN": "PII.Sensitive",
                "source": "Classification",
                "labelType": "Manual",
                "state": "Confirmed"
            }
        }
    ]

    patch_url = f"{OM_HOST}/v1/tables/{table_id}"
    patch_headers = {**HEADERS, "Content-Type": "application/json-patch+json"}
    resp = requests.patch(patch_url, json=table_patch, headers=patch_headers)
    if resp.status_code in [200, 201]:
        print(f"  ✓ Tagged table with PII.Sensitive")
    else:
        print(f"  ⚠ Table tag failed (may already be tagged): {resp.status_code}")

    # 3. Tag individual columns
    for col_name, tag_fqn in column_tags.items():
        col_index = next(
            (i for i, c in enumerate(columns) if c.get("name") == col_name), None
        )
        if col_index is None:
            print(f"  ⚠ Column '{col_name}' not found in table")
            continue

        col_id = columns[col_index].get("fullyQualifiedName") or col_name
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
            print(f"  ✓ Tagged column '{col_name}' → {tag_fqn}")
        else:
            print(f"  ✗ Failed to tag column '{col_name}': {resp.status_code} {resp.text[:100]}")


if __name__ == "__main__":
    print("Setting up PII classification tags...")

    # Ensure PII classification and tags exist
    ensure_classification_exists("PII", "Personally Identifiable Information")
    ensure_tag_exists("PII", "Sensitive")
    ensure_tag_exists("PII", "NonSensitive")

    # Tag the production table
    tag_table_pii(TABLE_FQN, PII_COLUMNS)

    print("\n✓ PII tagging complete!")
    print(f"  View at: {OM_HOST.replace('/api', '')}/table/{TABLE_FQN}")
