"""
Document model helper for MongoDB document creation.
"""
from datetime import datetime

def create_document_record(user_id: str, filename: str, file_path: str, file_size: int, file_hash: str = None) -> dict:
    """Create a new document metadata record for MongoDB."""
    return {
        'user_id': user_id,
        'filename': filename,
        'file_path': file_path,
        'file_size': file_size,
        'file_hash': file_hash,
        'page_count': 0,
        'status': 'processing',  # processing | processed | failed
        'uploaded_at': datetime.utcnow(),
        'chunk_count': 0,
    }
