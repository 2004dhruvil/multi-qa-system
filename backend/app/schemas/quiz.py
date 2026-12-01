"""
Quiz Pydantic schemas.
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class QuizQuestion(BaseModel):
    question: str
    options: List[str]       # Always 4 items: ["A) ...", "B) ...", "C) ...", "D) ..."]
    correct_answer: str      # e.g. "A"
    explanation: str


class QuizResponse(BaseModel):
    id: str
    document_id: str
    user_id: str
    filename: str
    questions: List[QuizQuestion]
    created_at: datetime


class QuizListItem(BaseModel):
    id: str
    document_id: str
    filename: str
    question_count: int
    created_at: datetime


class QuizGenerateRequest(BaseModel):
    document_id: str
    num_questions: int = 5
    difficulty: str = "Medium"
    topic: Optional[str] = ""
