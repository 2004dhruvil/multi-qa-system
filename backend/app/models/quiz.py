"""
Quiz model helper for MongoDB document creation.
"""
from datetime import datetime

def create_quiz_document(document_id: str, user_id: str, filename: str, questions: list) -> dict:
    """Create a new quiz document for insertion into MongoDB."""
    return {
        'document_id': document_id,
        'user_id': user_id,
        'filename': filename,
        'questions': questions,
        'created_at': datetime.utcnow(),
    }
