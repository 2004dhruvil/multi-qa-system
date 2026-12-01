"""
Chat/conversation model helpers for MongoDB.
"""
from datetime import datetime

def create_conversation_document(user_id: str, title: str) -> dict:
    """Create a new conversation document."""
    return {
        'user_id': user_id,
        'title': title,
        'created_at': datetime.utcnow(),
    }

def create_message_document(conversation_id: str, user_id: str, question: str, answer: str, sources: list) -> dict:
    """Create a new message document with Q&A and source citations."""
    return {
        'conversation_id': conversation_id,
        'user_id': user_id,
        'question': question,
        'answer': answer,
        'sources': sources,
        'created_at': datetime.utcnow(),
    }
