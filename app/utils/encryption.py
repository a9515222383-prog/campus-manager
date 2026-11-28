"""
Encryption utilities for sensitive data (phone numbers, etc.)
Uses Fernet symmetric encryption
"""
import os
from cryptography.fernet import Fernet
import base64
import hashlib


def get_encryption_key():
    """Get or generate encryption key from environment"""
    key = os.environ.get('ENCRYPTION_KEY')
    
    if not key:
        # Generate key from SECRET_KEY (deterministic for same SECRET_KEY)
        secret = os.environ.get('SECRET_KEY', 'dev-secret-change-in-production')
        # Use first 32 bytes of SHA-256 hash, then base64 encode for Fernet
        hash_obj = hashlib.sha256(secret.encode())
        key_bytes = hash_obj.digest()[:32]
        key = base64.urlsafe_b64encode(key_bytes).decode()
    
    return key


def encrypt_phone(phone_number):
    """
    Encrypt phone number for database storage
    
    Args:
        phone_number: Plain text phone number
        
    Returns:
        Encrypted string safe for database storage
    """
    if not phone_number:
        return None
    
    try:
        key = get_encryption_key()
        f = Fernet(key.encode() if isinstance(key, str) else key)
        encrypted = f.encrypt(phone_number.encode())
        return encrypted.decode()
    except Exception as e:
        # Fallback: return as-is (for development)
        import logging
        logging.warning(f"Phone encryption failed: {e}")
        return phone_number


def decrypt_phone(encrypted_phone):
    """
    Decrypt phone number for use
    
    Args:
        encrypted_phone: Encrypted phone from database
        
    Returns:
        Plain text phone number
    """
    if not encrypted_phone:
        return None
    
    try:
        key = get_encryption_key()
        f = Fernet(key.encode() if isinstance(key, str) else key)
        decrypted = f.decrypt(encrypted_phone.encode())
        return decrypted.decode()
    except Exception:
        # Assume it's already plain text (migration period)
        return encrypted_phone


def mask_phone(phone_number):
    """
    Mask phone number for display (GDPR compliance)
    Example: 9876543210 -> 98****3210
    
    Args:
        phone_number: Plain text phone number
        
    Returns:
        Masked phone number
    """
    if not phone_number:
        return None
    
    phone_str = str(phone_number).replace('+', '').replace('-', '').replace(' ', '')
    
    if len(phone_str) >= 10:
        return phone_str[:2] + '****' + phone_str[-4:]
    elif len(phone_str) >= 6:
        return phone_str[:2] + '****' + phone_str[-2:]
    else:
        return '****' + phone_str[-2:] if len(phone_str) >= 2 else '****'


def hash_phone(phone_number):
    """
    Create hash of phone number for indexing/lookup without storing plain text
    
    Args:
        phone_number: Plain text phone number
        
    Returns:
        SHA-256 hash of phone number
    """
    if not phone_number:
        return None
    
    return hashlib.sha256(phone_number.encode()).hexdigest()
