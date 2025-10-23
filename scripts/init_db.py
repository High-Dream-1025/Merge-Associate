#!/usr/bin/env python3
"""
Initialize database without using Alembic

This script creates all tables directly using SQLAlchemy.
Use this when Alembic is not working properly.

Usage:
    python scripts/init_db.py
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import Base, engine
from app.models import *  # Import all models

def main():
    print("=" * 60)
    print("Merge Amazon Associates - Database Initialization")
    print("=" * 60)
    print()
    
    try:
        print("Creating all tables...")
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully!")
        print()
        
        print("Tables created:")
        for table_name in Base.metadata.tables.keys():
            print(f"  - {table_name}")
        print()
        
        print("✓ Database initialization complete!")
        print()
        print("Next steps:")
        print("1. Start the API: uvicorn app.main:app --reload")
        print("2. Visit: http://localhost:8000/docs")
        print("3. Test: curl http://localhost:8000/health")
        
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
