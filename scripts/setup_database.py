#!/usr/bin/env python3
"""
Database Setup Script for Merge Amazon Associates Integration

This script helps you set up the database without requiring manual PostgreSQL setup.
It provides instructions and can create the initial migration.

Usage:
    python scripts/setup_database.py
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header():
    print("=" * 70)
    print("Merge Amazon Associates - Database Setup")
    print("=" * 70)
    print()

def check_postgresql():
    """Check if PostgreSQL is available"""
    try:
        result = subprocess.run(['psql', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✓ PostgreSQL client found: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ PostgreSQL client not found")
        return False

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✓ Docker found: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ Docker not found")
        return False

def create_initial_migration():
    """Create the initial database migration"""
    print("\nCreating initial migration...")
    try:
        # Set environment variables for migration
        env = os.environ.copy()
        env['DATABASE_URL'] = 'sqlite:///./merge_amazon.db'
        env['DATABASE_URL_SYNC'] = 'sqlite:///./merge_amazon.db'
        env['SECRET_KEY'] = 'temp-secret-key-for-migration'
        env['ENCRYPTION_KEY'] = 'temp-encryption-key-for-migration'
        
        # Create migration
        result = subprocess.run([
            'alembic', 'revision', '--autogenerate', '-m', 'Initial migration'
        ], env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ Initial migration created successfully")
            return True
        else:
            print(f"✗ Migration creation failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error creating migration: {e}")
        return False

def show_setup_options():
    """Show different setup options"""
    print("\n" + "=" * 70)
    print("SETUP OPTIONS")
    print("=" * 70)
    print()
    
    print("Option 1: Use SQLite (Easiest - No setup required)")
    print("-" * 50)
    print("1. Update .env file:")
    print("   DATABASE_URL=sqlite:///./merge_amazon.db")
    print("   DATABASE_URL_SYNC=sqlite:///./merge_amazon.db")
    print()
    print("2. Run migration:")
    print("   alembic upgrade head")
    print()
    print("3. Start the application:")
    print("   uvicorn app.main:app --reload")
    print()
    
    print("Option 2: Use PostgreSQL (Recommended for production)")
    print("-" * 50)
    print("1. Install PostgreSQL:")
    print("   Ubuntu/Debian: sudo apt install postgresql postgresql-contrib")
    print("   macOS: brew install postgresql")
    print()
    print("2. Start PostgreSQL:")
    print("   Ubuntu/Debian: sudo systemctl start postgresql")
    print("   macOS: brew services start postgresql")
    print()
    print("3. Create database and user:")
    print("   sudo -u postgres psql")
    print("   CREATE DATABASE merge_amazon;")
    print("   CREATE USER merge_user WITH PASSWORD 'merge_password';")
    print("   GRANT ALL PRIVILEGES ON DATABASE merge_amazon TO merge_user;")
    print("   \\q")
    print()
    print("4. Run migration:")
    print("   alembic upgrade head")
    print()
    
    print("Option 3: Use Docker (Easiest for development)")
    print("-" * 50)
    print("1. Start services:")
    print("   docker-compose up -d postgres redis")
    print()
    print("2. Run migration:")
    print("   docker-compose exec api alembic upgrade head")
    print()
    print("3. Start application:")
    print("   docker-compose up -d")
    print()

def update_env_for_sqlite():
    """Update .env file to use SQLite"""
    env_file = Path('.env')
    if not env_file.exists():
        print("✗ .env file not found")
        return False
    
    # Read current .env
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Update database URLs
    content = content.replace(
        'DATABASE_URL=postgresql+asyncpg://merge_user:merge_password@localhost:5432/merge_amazon',
        'DATABASE_URL=sqlite:///./merge_amazon.db'
    )
    content = content.replace(
        'DATABASE_URL_SYNC=postgresql://merge_user:merge_password@localhost:5432/merge_amazon',
        'DATABASE_URL_SYNC=sqlite:///./merge_amazon.db'
    )
    
    # Write back
    with open(env_file, 'w') as f:
        f.write(content)
    
    print("✓ Updated .env file to use SQLite")
    return True

def main():
    print_header()
    
    # Check prerequisites
    print("Checking prerequisites...")
    postgres_available = check_postgresql()
    docker_available = check_docker()
    
    print()
    
    if not postgres_available and not docker_available:
        print("⚠️  Neither PostgreSQL nor Docker is available.")
        print("   Using SQLite for development...")
        print()
        
        if update_env_for_sqlite():
            print("\n✓ Database configuration updated for SQLite")
            print("\nNext steps:")
            print("1. Run: alembic upgrade head")
            print("2. Run: uvicorn app.main:app --reload")
            print("3. Visit: http://localhost:8000/docs")
        else:
            print("✗ Failed to update configuration")
            sys.exit(1)
    else:
        show_setup_options()
    
    print("\n" + "=" * 70)
    print("For more help, see:")
    print("- docs/SETUP_GUIDE.md")
    print("- README.md")
    print("=" * 70)

if __name__ == "__main__":
    main()
