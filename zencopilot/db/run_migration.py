#!/usr/bin/env python3
"""
Database migration runner

Usage:
    python db/run_migration.py <migration_file.sql>
    
Example:
    python db/run_migration.py db/migrations/001_add_streets_and_edges.sql
"""
import os
import sys
from dotenv import load_dotenv
import psycopg2

def run_migration(migration_file: str):
    """Run a SQL migration file against the database"""
    
    # Load environment variables
    load_dotenv()
    
    if not os.path.exists(migration_file):
        print(f"❌ Migration file not found: {migration_file}")
        sys.exit(1)
    
    # Read migration file
    with open(migration_file, 'r') as f:
        migration_sql = f.read()
    
    print(f"Running migration: {migration_file}")
    print("=" * 70)
    
    # Connect to database
    try:
        conn = psycopg2.connect(os.getenv('DATABASE_URL'))
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Execute migration
        cursor.execute(migration_sql)
        
        print("✅ Migration completed successfully!")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python db/run_migration.py <migration_file.sql>")
        sys.exit(1)
    
    run_migration(sys.argv[1])

