"""Encryption utilities for sensitive data"""

from cryptography.fernet import Fernet
from app.config import get_settings
import base64

settings = get_settings()


class EncryptionService:
    """Service for encrypting/decrypting sensitive data like API credentials"""
    
    def __init__(self):
        # Ensure encryption key is properly formatted
        key = settings.ENCRYPTION_KEY
        
        # If key is not base64 encoded, encode it
        try:
            # Try to use it directly
            self.cipher = Fernet(key.encode() if isinstance(key, str) else key)
        except Exception:
            # Generate a valid key from the provided string
            # This ensures backward compatibility
            key_bytes = key.encode() if isinstance(key, str) else key
            # Pad or truncate to 32 bytes
            key_bytes = key_bytes[:32].ljust(32, b'0')
            # Base64 encode it
            encoded_key = base64.urlsafe_b64encode(key_bytes)
            self.cipher = Fernet(encoded_key)
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt a plaintext string
        
        Args:
            plaintext: The string to encrypt
            
        Returns:
            Base64-encoded encrypted string
        """
        if not plaintext:
            return ""
        
        encrypted_bytes = self.cipher.encrypt(plaintext.encode())
        return encrypted_bytes.decode()
    
    def decrypt(self, encrypted_text: str) -> str:
        """
        Decrypt an encrypted string
        
        Args:
            encrypted_text: The encrypted string to decrypt
            
        Returns:
            Original plaintext string
        """
        if not encrypted_text:
            return ""
        
        decrypted_bytes = self.cipher.decrypt(encrypted_text.encode())
        return decrypted_bytes.decode()
    
    def mask_string(self, text: str, visible_chars: int = 3, mask_char: str = '*') -> str:
        """
        Mask a string for display purposes
        
        Args:
            text: String to mask
            visible_chars: Number of characters to leave visible at start
            mask_char: Character to use for masking
            
        Returns:
            Masked string (e.g., "sel***-21")
        """
        if not text or len(text) <= visible_chars:
            return text
        
        # For associate tags like "selinaswelt-21", show first few chars and suffix
        if '-' in text:
            parts = text.split('-')
            prefix = parts[0][:visible_chars]
            suffix = '-' + parts[-1] if len(parts) > 1 else ''
            mask_length = len(text) - len(prefix) - len(suffix)
            return f"{prefix}{mask_char * min(mask_length, 5)}{suffix}"
        else:
            prefix = text[:visible_chars]
            mask_length = len(text) - visible_chars
            return f"{prefix}{mask_char * min(mask_length, 5)}"


# Global instance
encryption_service = EncryptionService()


def encrypt_credential(plaintext: str) -> str:
    """Helper function to encrypt credentials"""
    return encryption_service.encrypt(plaintext)


def decrypt_credential(encrypted_text: str) -> str:
    """Helper function to decrypt credentials"""
    return encryption_service.decrypt(encrypted_text)


def mask_credential(text: str) -> str:
    """Helper function to mask credentials for display"""
    return encryption_service.mask_string(text)


def generate_encryption_key() -> str:
    """Generate a new Fernet encryption key"""
    return Fernet.generate_key().decode()

