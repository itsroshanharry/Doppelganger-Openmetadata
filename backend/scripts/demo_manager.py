#!/usr/bin/env python3
"""
Demo Manager - Manage demo data for Project Doppelgänger

Usage:
    python demo_manager.py reset              # Clean everything and start fresh
    python demo_manager.py create-table       # Create additional demo table
    python demo_manager.py list               # List all tables
    python demo_manager.py clean-sandbox      # Only clean sandbox (keep production)
"""

import sys
import psycopg2
from psycopg2 import sql
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

# Connection details
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "doppel_db",
    "user": "doppel",
    "password": "doppel"
}


def get_connection():
    """Get database connection."""
    return psycopg2.connect(**DB_CONFIG)


def reset_all():
    """Reset everything - drop and recreate schemas with fresh data."""
    print("🔄 Resetting all data...")
    
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Drop schemas
    print("  Dropping sandbox schema...")
    cursor.execute("DROP SCHEMA IF EXISTS sandbox CASCADE")
    
    print("  Dropping production schema...")
    cursor.execute("DROP SCHEMA IF EXISTS production CASCADE")
    
    # Recreate schemas
    print("  Creating production schema...")
    cursor.execute("CREATE SCHEMA production")
    
    print("  Creating sandbox schema...")
    cursor.execute("CREATE SCHEMA sandbox")
    
    # Create the main demo table
    print("  Creating users_financial_data table...")
    create_users_financial_table(cursor)
    
    cursor.close()
    conn.close()
    
    print("✅ Reset complete!")
    print("\nNext steps:")
    print("  1. Run: python scripts/run_ingestion.py")
    print("  2. Run: python scripts/tag_pii.py")
    print("  3. Run: python test_e2e.py")


def clean_sandbox_only():
    """Clean only sandbox schema, keep production intact."""
    print("🧹 Cleaning sandbox schema only...")
    
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    cursor.execute("DROP SCHEMA IF EXISTS sandbox CASCADE")
    cursor.execute("CREATE SCHEMA sandbox")
    
    cursor.close()
    conn.close()
    
    print("✅ Sandbox cleaned!")
    print("Production data is intact. You can run the workflow again.")


def create_users_financial_table(cursor):
    """Create the main users_financial_data table with 50 rows."""
    
    # Create table
    cursor.execute("""
        CREATE TABLE production.users_financial_data (
            user_id SERIAL PRIMARY KEY,
            full_name VARCHAR(100),
            email VARCHAR(100),
            phone VARCHAR(20),
            address TEXT,
            account_balance DECIMAL(12, 2),
            credit_score INTEGER,
            last_login TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert 50 rows
    print("  Inserting 50 sample rows...")
    for i in range(50):
        cursor.execute("""
            INSERT INTO production.users_financial_data 
            (full_name, email, phone, address, account_balance, credit_score, last_login)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            fake.name(),
            fake.email(),
            fake.phone_number(),
            fake.address().replace('\n', ', '),
            round(random.uniform(100, 50000), 2),
            random.randint(300, 850),
            datetime.now() - timedelta(days=random.randint(1, 365))
        ))
    
    print("  ✓ Created users_financial_data with 50 rows")


def create_customer_orders_table():
    """Create an additional demo table: customer_orders."""
    print("📦 Creating customer_orders table...")
    
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS production.customer_orders CASCADE")
    
    # Create table
    cursor.execute("""
        CREATE TABLE production.customer_orders (
            order_id SERIAL PRIMARY KEY,
            customer_name VARCHAR(100),
            customer_email VARCHAR(100),
            customer_phone VARCHAR(50),
            shipping_address TEXT,
            order_total DECIMAL(10, 2),
            order_date TIMESTAMP,
            status VARCHAR(20),
            payment_method VARCHAR(50)
        )
    """)
    
    # Insert 75 rows
    print("  Inserting 75 sample orders...")
    statuses = ['pending', 'shipped', 'delivered', 'cancelled']
    payment_methods = ['credit_card', 'debit_card', 'paypal', 'bank_transfer']
    
    for i in range(75):
        cursor.execute("""
            INSERT INTO production.customer_orders 
            (customer_name, customer_email, customer_phone, shipping_address, 
             order_total, order_date, status, payment_method)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            fake.name(),
            fake.email(),
            fake.phone_number(),
            fake.address().replace('\n', ', '),
            round(random.uniform(10, 1000), 2),
            datetime.now() - timedelta(days=random.randint(1, 180)),
            random.choice(statuses),
            random.choice(payment_methods)
        ))
    
    cursor.close()
    conn.close()
    
    print("✅ Created customer_orders with 75 rows")
    print("\nTable FQN: doppelganger_postgres.doppel_db.production.customer_orders")
    print("\nPII columns to tag: customer_name, customer_email, customer_phone, shipping_address")
    print("\nNext steps:")
    print("  1. Re-run ingestion: python scripts/run_ingestion.py")
    print("  2. Tag PII manually in OpenMetadata UI or create a script")


def create_employee_records_table():
    """Create another demo table: employee_records."""
    print("👥 Creating employee_records table...")
    
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS production.employee_records CASCADE")
    
    # Create table
    cursor.execute("""
        CREATE TABLE production.employee_records (
            employee_id SERIAL PRIMARY KEY,
            full_name VARCHAR(100),
            email VARCHAR(100),
            phone VARCHAR(50),
            ssn VARCHAR(11),
            home_address TEXT,
            salary DECIMAL(10, 2),
            department VARCHAR(50),
            hire_date DATE,
            emergency_contact VARCHAR(100),
            emergency_phone VARCHAR(50)
        )
    """)
    
    # Insert 60 rows
    print("  Inserting 60 sample employees...")
    departments = ['Engineering', 'Sales', 'Marketing', 'HR', 'Finance', 'Operations']
    
    for i in range(60):
        cursor.execute("""
            INSERT INTO production.employee_records 
            (full_name, email, phone, ssn, home_address, salary, department, 
             hire_date, emergency_contact, emergency_phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            fake.name(),
            fake.email(),
            fake.phone_number(),
            fake.ssn(),
            fake.address().replace('\n', ', '),
            round(random.uniform(40000, 150000), 2),
            random.choice(departments),
            fake.date_between(start_date='-10y', end_date='today'),
            fake.name(),
            fake.phone_number()
        ))
    
    cursor.close()
    conn.close()
    
    print("✅ Created employee_records with 60 rows")
    print("\nTable FQN: doppelganger_postgres.doppel_db.production.employee_records")
    print("\nPII columns to tag: full_name, email, phone, ssn, home_address, emergency_contact, emergency_phone")
    print("\nNext steps:")
    print("  1. Re-run ingestion: python scripts/run_ingestion.py")
    print("  2. Tag PII manually in OpenMetadata UI or create a script")


def create_patient_records_table():
    """Create healthcare demo table: patient_records."""
    print("🏥 Creating patient_records table...")
    
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS production.patient_records CASCADE")
    
    # Create table
    cursor.execute("""
        CREATE TABLE production.patient_records (
            patient_id SERIAL PRIMARY KEY,
            full_name VARCHAR(100),
            date_of_birth DATE,
            ssn VARCHAR(11),
            email VARCHAR(100),
            phone VARCHAR(50),
            home_address TEXT,
            insurance_id VARCHAR(50),
            blood_type VARCHAR(5),
            diagnosis TEXT,
            medication TEXT,
            last_visit_date DATE,
            primary_physician VARCHAR(100),
            emergency_contact_name VARCHAR(100),
            emergency_contact_phone VARCHAR(50)
        )
    """)
    
    # Insert 80 rows
    print("  Inserting 80 sample patient records...")
    blood_types = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    diagnoses = [
        'Hypertension', 'Type 2 Diabetes', 'Asthma', 'Arthritis', 
        'Depression', 'Anxiety', 'Migraine', 'Back Pain',
        'High Cholesterol', 'GERD', 'Allergies', 'Insomnia'
    ]
    medications = [
        'Lisinopril', 'Metformin', 'Albuterol', 'Ibuprofen',
        'Sertraline', 'Omeprazole', 'Atorvastatin', 'Levothyroxine',
        'Amlodipine', 'Gabapentin', 'Losartan', 'Metoprolol'
    ]
    
    for i in range(80):
        cursor.execute("""
            INSERT INTO production.patient_records 
            (full_name, date_of_birth, ssn, email, phone, home_address, 
             insurance_id, blood_type, diagnosis, medication, last_visit_date,
             primary_physician, emergency_contact_name, emergency_contact_phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            fake.name(),
            fake.date_of_birth(minimum_age=18, maximum_age=90),
            fake.ssn(),
            fake.email(),
            fake.phone_number(),
            fake.address().replace('\n', ', '),
            f"INS-{random.randint(100000, 999999)}",
            random.choice(blood_types),
            random.choice(diagnoses),
            random.choice(medications),
            fake.date_between(start_date='-2y', end_date='today'),
            f"Dr. {fake.name()}",
            fake.name(),
            fake.phone_number()
        ))
    
    cursor.close()
    conn.close()
    
    print("✅ Created patient_records with 80 rows")
    print("\nTable FQN: doppelganger_postgres.doppel_db.production.patient_records")
    print("\nPII columns to tag: full_name, date_of_birth, ssn, email, phone, home_address,")
    print("                     insurance_id, diagnosis, medication, primary_physician,")
    print("                     emergency_contact_name, emergency_contact_phone")
    print("\nNext steps:")
    print("  1. Re-run ingestion: python scripts/run_ingestion.py")
    print("  2. Tag PII: python scripts/tag_all_pii.py")


def list_all_tables():
    """List all tables in production and sandbox."""
    conn = get_connection()
    cursor = conn.cursor()
    
    print("\n" + "=" * 80)
    print("📊 ALL TABLES")
    print("=" * 80)
    
    cursor.execute("""
        SELECT 
            schemaname, 
            tablename,
            pg_size_pretty(pg_total_relation_size(schemaname || '.' || tablename)) as size
        FROM pg_tables
        WHERE schemaname IN ('production', 'sandbox')
        ORDER BY schemaname, tablename
    """)
    
    tables = cursor.fetchall()
    
    if not tables:
        print("No tables found in production or sandbox schemas.")
    else:
        print(f"\n{'Schema':<15} {'Table':<40} {'Size':<10}")
        print("-" * 80)
        for schema, table, size in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {schema}.{table}")
            count = cursor.fetchone()[0]
            print(f"{schema:<15} {table:<40} {size:<10} ({count} rows)")
    
    cursor.close()
    conn.close()
    print()


def show_help():
    """Show usage help."""
    print("""
🎭 Project Doppelgänger - Demo Manager

Commands:
  reset              Reset everything (drop all schemas, recreate with fresh data)
  clean-sandbox      Clean only sandbox schema (keep production intact)
  create-orders      Create customer_orders demo table (75 rows)
  create-employees   Create employee_records demo table (60 rows)
  create-patients    Create patient_records demo table (80 rows)
  list               List all tables with row counts
  help               Show this help message

Examples:
  # Start fresh before demo
  python demo_manager.py reset
  
  # Run workflow multiple times (keeps production, cleans sandbox)
  python demo_manager.py clean-sandbox
  
  # Add more demo tables
  python demo_manager.py create-orders
  python demo_manager.py create-employees
  python demo_manager.py create-patients
  
  # See what you have
  python demo_manager.py list

Typical Demo Workflow:
  1. python demo_manager.py reset
  2. python scripts/run_ingestion.py
  3. python scripts/tag_pii.py
  4. python test_e2e.py  (or use frontend)
  5. python demo_manager.py clean-sandbox  (to run again)
  6. python test_e2e.py  (run again with clean sandbox)
""")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_help()
        sys.exit(0)
    
    command = sys.argv[1].lower()
    
    try:
        if command == "reset":
            reset_all()
        elif command == "clean-sandbox":
            clean_sandbox_only()
        elif command == "create-orders":
            create_customer_orders_table()
        elif command == "create-employees":
            create_employee_records_table()
        elif command == "create-patients":
            create_patient_records_table()
        elif command == "list":
            list_all_tables()
        elif command == "help":
            show_help()
        else:
            print(f"❌ Unknown command: {command}")
            print("Run 'python demo_manager.py help' for usage")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
