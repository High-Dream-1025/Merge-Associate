#!/usr/bin/env python3
"""
Generate secure keys for Merge Amazon Associates Integration

This script generates secure random keys for:
1. SECRET_KEY - JWT token signing
2. ENCRYPTION_KEY - Credential encryption

Usage:
    python scripts/generate_keys.py

Output:
    Prints keys to stdout (copy to .env file)
"""

import secrets
from cryptography.fernet import Fernet


def generate_secret_key() -> str:
    """Generate a secure random secret key for JWT tokens"""
    return secrets.token_hex(32)


def generate_encryption_key() -> str:
    """Generate a Fernet encryption key for credential storage"""
    return Fernet.generate_key().decode()


def main():
    print("=" * 70)
    print("Merge Amazon Associates - Secure Key Generator")
    print("=" * 70)
    print()
    
    # Generate keys
    secret_key = generate_secret_key()
    encryption_key = generate_encryption_key()
    
    print("Copy these values to your .env file:")
    print()
    print("-" * 70)
    print(f"SECRET_KEY={secret_key}")
    print(f"ENCRYPTION_KEY={encryption_key}")
    print("-" * 70)
    print()
    
    print("⚠️  IMPORTANT SECURITY NOTES:")
    print("   1. Keep these keys secret - never commit to version control")
    print("   2. Use different keys for each environment (dev, staging, prod)")
    print("   3. Rotate keys periodically (e.g., every 90 days)")
    print("   4. Store production keys in secure key management (AWS Secrets, etc.)")
    print()
    
    print("✓ Keys generated successfully!")
    print()


if __name__ == "__main__":
    main()

