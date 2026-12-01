"""
User model helper for MongoDB document creation.
"""
from datetime import datetime

def create_user_document(full_name: str, email: str, password_hash: str) -> dict:
    """Create a new user document for insertion into MongoDB."""
    return {
        'full_name': full_name,
        'email': email,
        'password_hash': password_hash,
        'created_at': datetime.utcnow(),
    }
