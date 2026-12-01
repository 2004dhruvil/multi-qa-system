from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ChatQuery(BaseModel):
    question: str
    conversation_id: Optional[str] = None

class SourceInfo(BaseModel):
    document_id: str
    filename: str
    page_number: int
    chunk_text: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceInfo]
    conversation_id: str
    message_id: str

class ConversationResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    message_count: int

class MessageResponse(BaseModel):
    id: str
    question: str
    answer: str
    sources: List[SourceInfo]
    created_at: datetime
